"""Overlay the proposed AM01 framing grid on the stilt plan and the typical floor plan.

Run: python3 AM01/tools/frame_overlay.py   (from the repo root)
Writes AM01/framing/AM01_Framing_on_Plans.png and prints a wall-fit check.
Units: metres. X from the W building line, Z (plan Y) from the rear (N) building line.
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRW = os.path.join(ROOT, "drawings")
OUT = os.path.join(ROOT, "framing")
os.makedirs(OUT, exist_ok=True)

W, D = 15.37, 26.83
GX = {"A": 0.115, "B": 4.90, "C": 11.30, "D": 15.255}
GZ = [0.115, 5.385, 10.655, 15.925, 21.195, 26.715]
CORE = {"C3", "C4", "D3", "D4"}
BLADES = {"A3", "A4", "B3", "B4"}
XS = list(GX)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def f(sz, b=False):
    try: return ImageFont.truetype(FONTB if b else FONT, sz)
    except OSError: return ImageFont.load_default()


def col_rect(xk, zi, kind):
    cx, cz = GX[xk], GZ[zi]
    lx, lz = (0.6, 0.23) if kind == "rcc" else (0.2, 0.2)
    x0, x1, z0, z1 = cx - lx / 2, cx + lx / 2, cz - lz / 2, cz + lz / 2
    if xk == "A": x0, x1 = 0, lx
    if xk == "D": x0, x1 = W - lx, W
    if xk == "C" and kind == "rcc": x0, x1 = 11.0, 11.6
    if zi == 0: z0, z1 = 0, lz
    if zi == 5: z0, z1 = D - lz, D
    return x0, x1, z0, z1


def nodes():
    for x in XS:
        for i in range(6):
            nid = f"{x}{i+1}"
            if nid not in CORE:
                yield x, i, nid


def beams(option):
    """(name, axis, fixed, a, b, width, below_slab_mm, section)"""
    out = []
    skip = lambda p, q: p in CORE and q in CORE
    for i, z in enumerate(GZ):
        for k in range(3):
            xa, xb = XS[k], XS[k + 1]
            if skip(f"{xa}{i+1}", f"{xb}{i+1}"): continue
            span = GX[xb] - GX[xa]
            out.append((f"{xa}{i+1}-{xb}{i+1}", "x", z, GX[xa], GX[xb], span) )
    for x in XS:
        for i in range(5):
            if skip(f"{x}{i+1}", f"{x}{i+2}"): continue
            out.append((f"{x}{i+1}-{x}{i+2}", "z", GX[x], GZ[i], GZ[i + 1], GZ[i + 1] - GZ[i]))
    res = []
    for name, ax, fx, a, b, span in out:
        hall = ax == "x" and name.startswith("B")
        if option == "rcc":
            w, below, sec = (0.9, 150, "band 900x275") if hall else (0.23, 325, "230x450")
        else:
            if span > 6: w, below, sec = 0.14, 300, "ISMB 300"
            elif span >= 4: w, below, sec = 0.125, 250, "ISMB 250"
            else: w, below, sec = 0.10, 200, "ISMB 200"
        res.append((name, ax, fx, a, b, w, below, sec, span))
    return res


def wall_mask(im):
    px = im.load()
    def is_wall(x, y):
        r, g, b = px[x, y]
        return 150 <= r <= 205 and 140 <= g <= 190 and 120 <= b <= 175 and 10 <= r - b <= 45
    return is_wall


def clear_colour(clear):
    if clear >= 2.55: return (47, 138, 87)
    if clear >= 2.45: return (232, 146, 30)
    return (224, 82, 61)


def draw_frame(base, ox, oy, s, option, level, report=None):
    im = base.convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    P = lambda x, z: (ox + x * s, oy + z * s)
    # grid lines + bubbles
    for k, x in GX.items():
        d.line([P(x, -2.2), P(x, D + 1.2)], fill=(90, 96, 104, 200), width=1)
        cx, cy = P(x, -2.6); r = 13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=2)
        d.text((cx, cy), k, fill=(20, 20, 20, 255), font=f(14, True), anchor="mm")
    for i, z in enumerate(GZ):
        d.line([P(-2.2, z), P(W + 1.0, z)], fill=(90, 96, 104, 200), width=1)
        cx, cy = P(-2.6, z); r = 13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=2)
        d.text((cx, cy), str(i + 1), fill=(20, 20, 20, 255), font=f(14, True), anchor="mm")
    isw = wall_mask(base) if report is not None else None
    # beams
    if level == "floor":
        for name, ax, fx, a, b, w, below, sec, span in beams(option):
            clear = 2.75 - below / 1000 - (0.025 if option == "steel" else 0)
            c = clear_colour(clear)
            if ax == "x":
                z0, z1 = fx - w / 2, fx + w / 2
                if z0 < 0: z0, z1 = 0, w
                if z1 > D: z0, z1 = D - w, D
                x0, x1 = a, b
            else:
                x0, x1 = fx - w / 2, fx + w / 2
                if x0 < 0: x0, x1 = 0, w
                if x1 > W: x0, x1 = W - w, W
                z0, z1 = a, b
            wpx = max(4, (x1 - x0 if ax == "z" else z1 - z0) * s)
            q0, q1 = P(x0, z0), P(x1, z1)
            if ax == "x": q0, q1 = (q0[0], (q0[1] + q1[1]) / 2 - wpx / 2), (q1[0], (q0[1] + q1[1]) / 2 + wpx / 2)
            else: q0, q1 = ((q0[0] + q1[0]) / 2 - wpx / 2, q0[1]), ((q0[0] + q1[0]) / 2 + wpx / 2, q1[1])
            d.rectangle([q0, q1], fill=c + (110,), outline=c + (230,), width=1)
            if isw is not None:
                # share of the beam's centreline that runs inside a wall (sample inside the clear span)
                n_in = n = 0
                for t in range(40):
                    u = a + (b - a) * (0.06 + 0.88 * t / 39)
                    x, z = (u, fx) if ax == "x" else (fx, u)
                    if ax == "x": z = min(max(z, 0.12), D - 0.12)
                    else: x = min(max(x, 0.12), W - 0.12)
                    X, Y = P(x, z)
                    hit = any(isw(int(X + dx), int(Y + dy)) for dx in (-3, 0, 3) for dy in (-3, 0, 3))
                    n_in += hit; n += 1
                report.append(("beam", option, name, sec, round(span, 2), round(clear, 2), round(100 * n_in / n)))
    elif level == "stilt":
        for name, ax, fx, a, b, *_ in beams("rcc"):
            w = 1.2
            if ax == "x":
                z0, z1 = max(0, fx - w / 2), min(D, fx + w / 2); x0, x1 = a, b
            else:
                x0, x1 = max(0, fx - w / 2), min(W, fx + w / 2); z0, z1 = a, b
            d.rectangle([P(x0, z0), P(x1, z1)], fill=(160, 150, 135, 55), outline=(120, 110, 95, 120))
    # columns
    for x, i, nid in nodes():
        kind = "rcc" if (option == "rcc" or level == "stilt" or nid in BLADES) else "st"
        x0, x1, z0, z1 = col_rect(x, i, kind)
        fill = (47, 109, 181, 255) if kind == "st" else ((95, 88, 78, 255) if nid in BLADES and option == "steel" else (40, 40, 40, 255))
        d.rectangle([P(x0, z0), P(x1, z1)], fill=fill)
        if isw is not None and level == "floor":
            X0, Y0 = P(x0, z0); X1, Y1 = P(x1, z1)
            pts = [(int(X0 + (X1 - X0) * u / 6), int(Y0 + (Y1 - Y0) * v / 3)) for u in range(7) for v in range(4)]
            inw = sum(isw(*p) or isw(min(p[0] + 2, base.width - 1), p[1]) for p in pts)
            report.append(("col", option, nid, kind, None, None, round(100 * inw / len(pts))))
    # callouts where the frame cuts into rooms
    if level == "floor":
        for n, (x, z) in enumerate([(2.45, GZ[3]), (GX["B"], 24.0), (GX["B"], 26.5), (8.1, GZ[1]), (8.1, GZ[4])], 1):
            cx, cy = P(x, z); r = 15
            col = (224, 82, 61, 255) if n <= 3 else (40, 40, 40, 255)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=(255, 255, 255, 255), width=2)
            d.text((cx, cy), str(n), fill=(255, 255, 255, 255), font=f(16, True), anchor="mm")
    # core outline
    d.rectangle([P(11.0, GZ[2] - 0.1), P(W, GZ[3] + 0.1)], outline=(125, 119, 109, 255), width=3)
    return Image.alpha_composite(im, lay).convert("RGB")


def main():
    stilt = Image.open(os.path.join(DRW, "AM01_2U_STILT_S3.png")).convert("RGB")
    typ = Image.open(os.path.join(DRW, "AM01_TypFloor_Complete_2026-11-29.jpg")).convert("RGB")
    rep_rcc, rep_st = [], []
    # crop windows around the building (with room for bubbles)
    pad = Image.new("RGB", (stilt.width + 80, stilt.height), "white"); pad.paste(stilt, (80, 0)); stilt = pad
    st = draw_frame(stilt, 173, 193, 36.47, "rcc", "stilt").crop((0, 70, 800, 1345))
    tr = draw_frame(typ, 330, 335, 42.0, "rcc", "floor", rep_rcc).crop((200, 200, 1060, 1520))
    ts = draw_frame(typ, 330, 335, 42.0, "steel", "floor", rep_st).crop((200, 200, 1060, 1520))
    # compose
    H = 1320
    def fit(img):
        r = H / img.height
        return img.resize((int(img.width * r), H), Image.LANCZOS)
    panels = [(fit(st), "STILT S3 + columns (F1 band beams faint)"),
              (fit(tr), "TYPICAL FLOOR: CONCRETE (RCC)"),
              (fit(ts), "TYPICAL FLOOR: STEEL above F1")]
    gap, top, foot = 30, 150, 330
    Wt = sum(p.width for p, _ in panels) + gap * (len(panels) + 1)
    sheet = Image.new("RGB", (Wt, H + top + foot), "white")
    d = ImageDraw.Draw(sheet)
    d.text((gap, 22), "AM01 framing grid on plan: does it disturb the rooms?", fill=(20, 20, 20), font=f(34, True))
    d.text((gap, 70), "Grid A-D x 1-6 set out from the stilt bays (columns in the 230 strips between bay pairs). Beam band colour = clear height under it in a 2.75 room.",
           fill=(90, 96, 104), font=f(18))
    x = gap
    for img, cap in panels:
        sheet.paste(img, (x, top))
        d.text((x, top - 8), cap, fill=(20, 20, 20), font=f(18, True), anchor="lb")
        x += img.width + gap
    ly = top + H + 30
    items = [((40, 40, 40), "RCC column 230 x 600"), ((47, 109, 181), "Steel SHS 150 cased 200"), ((95, 88, 78), "RC blade (steel option)"),
             ((47, 138, 87), "beam: clear >= 2.55"), ((232, 146, 30), "beam: clear 2.45-2.55"), ((224, 82, 61), "beam: clear < 2.45")]
    lx = gap
    for c, t in items:
        d.rectangle([lx, ly, lx + 22, ly + 22], fill=c)
        d.text((lx + 30, ly + 11), t, fill=(20, 20, 20), font=f(17), anchor="lm")
        lx += 60 + int(d.textlength(t, font=f(17)))
    notes = [
        "1  Line 4 beam A4-B4 runs across the middle of the F children's bedroom (RCC 230x450: 2.42 clear; steel ISMB 250: 2.48).",
        "2  Line B (X 4.90) runs down the F master bedroom about 0.6 m in from its E wall (X ~5.5), so beam B5-B6 shows in the room.",
        "3  Column B6 lands inside the F master bay window (D3 opening, X 0.95-5.72 on the front face).",
        "4, 5  Hall beams B-C on lines 2 and 5 cross the R and F living/dining halls: RCC band 900x275 leaves 2.60; steel ISMB 300 leaves 2.43.",
        "Lines 2 and 3 sit 0.2-0.35 m off the bath and master walls: small downstand strips beside those walls unless the beams are set eccentric to sit in the wall.",
    ]
    for k, t in enumerate(notes):
        d.text((gap, ly + 48 + k * 27), t, fill=(224, 82, 61) if k < 3 else (20, 20, 20), font=f(18, k < 3))
    ly += 48 + len(notes) * 27
    d.text((gap, ly + 20), "Indicative, for discussion with the structural engineer. Wall-fit percentages in AM01/framing/wall_fit.csv.", fill=(90, 96, 104), font=f(16))
    out = os.path.join(OUT, "AM01_Framing_on_Plans.png")
    sheet.save(out, optimize=True)
    with open(os.path.join(OUT, "wall_fit.csv"), "w") as fh:
        fh.write("type,option,member,section,span_m,clear_m,pct_in_wall\n")
        for r in rep_rcc + rep_st:
            fh.write(",".join("" if v is None else str(v) for v in r) + "\n")
    print(out, sheet.size)
    for r in rep_rcc + rep_st:
        print(r)


if __name__ == "__main__":
    main()
