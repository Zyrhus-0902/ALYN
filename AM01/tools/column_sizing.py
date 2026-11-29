"""Rough column sizing from spans (tributary area), for AM01 framing v2.

Run from the repo root: python3 AM01/tools/column_sizing.py
Writes AM01/framing/column_sizes_v2.csv and prints a table.

Method (preliminary, for the engineer of record to confirm):
- Tributary area = half the distance to the next support each way (columns on the same
  line, the RC core, or the building edge) x half the distance to the next column line.
- Floor loads, kN/m2 unfactored, including slab, finishes, walls, beams and live load:
    RCC  floor 12, roof 8      Steel (F2 up) floor 9, roof 7      F1 plate (PT, RCC) 12
- Pu = 1.5 x load x area x moment allowance (interior 1.1, edge 1.25, corner 1.5).
- RCC short column (IS 456 cl 39.3): Pu = 0.4 fck Ac + 0.67 fy Asc, M30, Fe500.
  Stilt storey at 2.0 % steel, F1 and above at 1.5 %. Width fixed 230 (sits in the wall);
  length rounded up to 50 mm, minimum 300.
- Steel SHS, YST 350, buckling curve a, L = 2.92 m. Casing 25 each side must fit the 230 wall.
"""
import csv, math, os, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("fi", os.path.join(ROOT, "tools", "frame_inwalls.py"))
fi = importlib.util.module_from_spec(spec); spec.loader.exec_module(fi)
COLS, CORE, W, D = fi.COLS, fi.CORE, fi.W, fi.D

LOAD = {"rcc_floor": 12.0, "rcc_roof": 8.0, "st_floor": 9.0, "st_roof": 7.0, "f1": 12.0}
FCK, FY = 30.0, 500.0
LINE_X = {"A": 0.115, "B": 4.70, "C": 11.425, "D": 15.255}
# longest solid wall piece each column can grow into (m, along its long axis)
WALL_MAX = {"A1": 3.6, "A2": 1.36, "A3": 1.0, "A4": 1.2, "A5": 0.73, "A6": 0.89, "A7": 0.6,
            "B1": 1.17, "B2": 4.5, "B3": 4.5, "B4": 0.45, "B5": 0.6,
            "C1": 3.5, "C2": 0.6, "C3": 0.6, "C4": 1.9,
            "D1": 1.14, "D2": 1.0, "D3": 1.0, "D4": 1.06}
SHS = [(100, 5, 18.4), (120, 5, 22.4), (150, 5, 28.4), (150, 6, 33.6), (180, 6, 40.8), (200, 6, 45.6), (200, 8, 59.7)]


def tributary():
    out = {}
    lines = {k: sorted([c for c in COLS if c[0] == k], key=lambda c: (COLS[c][2] + COLS[c][3]) / 2) for k in "ABCD"}
    xs = [LINE_X[k] for k in "ABCD"]
    for k, ids in lines.items():
        i = "ABCD".index(k)
        xl = 0.0 if i == 0 else (xs[i] - xs[i - 1]) / 2
        xr = W - xs[i] if i == 3 else (xs[i + 1] - xs[i]) / 2
        bx = xl + (xs[i] if i == 0 else 0) + xr
        zc = [(c, (COLS[c][2] + COLS[c][3]) / 2) for c in ids]
        supports = [z for _, z in zc]
        if k in "CD": supports += [CORE[2], CORE[3]]  # core faces carry the middle
        supports = sorted(supports)
        for c, z in zc:
            j = supports.index(z)
            zl = z if j == 0 else (z - supports[j - 1]) / 2
            zr = D - z if j == len(supports) - 1 else (supports[j + 1] - z) / 2
            if k in "CD" and supports[j - 1:j] == [CORE[3]]: zl = (z - CORE[3]) / 2
            edge_x = k in "AD"
            edge_z = j == 0 or j == len(supports) - 1
            f = 1.5 if (edge_x and edge_z) else 1.25 if (edge_x or edge_z) else 1.1
            out[c] = (round(bx, 2), round(zl + zr, 2), round(bx * (zl + zr), 1), f)
    return out


def rcc_len(pu_kn, p, fck=FCK):
    sig = 0.4 * fck * (1 - p) + 0.67 * FY * p
    ac = pu_kn * 1e3 / sig
    L = max(300, math.ceil(ac / 230 / 50) * 50)
    return L, round(ac / 1e3)


def shs(pu_kn):
    E, fy, L = 200000, 350, 2920
    for b, t, A in SHS:
        r = 0.39 * b
        lam = L / r
        ln = lam / (math.pi * math.sqrt(E / fy))
        phi = 0.5 * (1 + 0.21 * (ln - 0.2) + ln ** 2)
        chi = min(1, 1 / (phi + math.sqrt(phi ** 2 - ln ** 2)))
        cap = chi * fy / 1.1 * A * 100 / 1e3
        if cap >= pu_kn:
            return f"SHS {b}x{b}x{t}", round(cap), b
    return "SHS > 200x8", None, 999


def main():
    trib = tributary()
    rows = []
    for c in COLS:
        bx, bz, A, f = trib[c]
        rcc_stilt = 1.5 * f * A * (LOAD["f1"] + 2 * LOAD["rcc_floor"] + LOAD["rcc_roof"])
        rcc_up = 1.5 * f * A * (2 * LOAD["rcc_floor"] + LOAD["rcc_roof"])
        st_stilt = 1.5 * f * A * (LOAD["f1"] + 2 * LOAD["st_floor"] + LOAD["st_roof"])
        st_up = 1.5 * f * A * (2 * LOAD["st_floor"] + LOAD["st_roof"])
        Ls, _ = rcc_len(rcc_stilt, 0.02)
        Lu, _ = rcc_len(rcc_up, 0.015)
        Lss, _ = rcc_len(st_stilt, 0.02)
        sec, cap, b = shs(st_up)
        grade = "M30"
        if Lu / 1000 > WALL_MAX[c] + 1e-6:          # too long for its wall on F1 up: go up a grade, 3 % steel
            grade = "M40 3% F1 up"                   # (the stilt has no walls, so the stilt size stays M30)
            Lu, _ = rcc_len(rcc_up, 0.03, 40)
        if b + 50 > 230:                            # cased SHS would not fit the wall: keep it RCC
            sec = f"RCC 230x{Lu} (cased SHS too wide)"
        fits = Lu / 1000 <= WALL_MAX[c] + 1e-6     # walls exist from F1 up only
        rows.append(dict(id=c, trib_x=bx, trib_y=bz, area_m2=A, factor=f,
                         rcc_Pu_stilt_kN=round(rcc_stilt), grade=grade, rcc_stilt=f"230x{Ls}", rcc_F1_up=f"230x{Lu}",
                         steel_opt_stilt=f"230x{Lss}", steel_Pu_F2_kN=round(st_up), steel_F2_up=sec,
                         casing_fits_230=b + 50 <= 230, wall_piece_m=WALL_MAX[c], rcc_F1_up_fits_wall=fits))
    with open(os.path.join(ROOT, "framing", "column_sizes_v2.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    hdr = f"{'id':4}{'area':>7}{'f':>6}{'Pu stilt':>10}{'RCC stilt':>11}{'RCC F1+':>10}{'St opt stilt':>13}{'Steel F2+':>17}  fits"
    print(hdr)
    for r in rows:
        print(f"{r['id']:4}{r['area_m2']:>7}{r['factor']:>6}{r['rcc_Pu_stilt_kN']:>10}{r['rcc_stilt']:>11}{r['rcc_F1_up']:>10}{r['steel_opt_stilt']:>13}{r['steel_F2_up']:>17}  "
              f"{r['grade']:14}{'ok' if r['rcc_F1_up_fits_wall'] else 'LONGER THAN WALL ' + str(r['wall_piece_m'])}{'' if r['casing_fits_230'] else ' casing>230'}")
    return rows


if __name__ == "__main__":
    main()
