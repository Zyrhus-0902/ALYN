"""AM01 framing v2: every column set inside a wall of the typical floor.

Run from the repo root: python3 AM01/tools/frame_inwalls.py
Writes AM01/framing/AM01_Framing_InWalls.png and AM01/framing/columns_v2.csv.
Metres. X from the W building line, Z (plan Y) from the rear (N) building line.

Moves against v1 (regular grid):
- W parking row shifts 0.23 east (bays X 0.23-5.73, aisle 5.73-11.23 clear 5.50).
  A columns then run lengthwise inside the W outer wall, outside the bays.
- C columns run lengthwise inside the C wall (X 11.31-11.54); D inside the E outer wall.
- Only line B stays in the 230 strips between bays, at the three cross walls
  Y 5.71 / 13.50 / 21.44 that line B meets. Bays re-pitched 2 + 3 + 3 + 2 = 10.
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRW, OUT = os.path.join(ROOT, "drawings"), os.path.join(ROOT, "framing")
W, D = 15.37, 26.83
FONT, FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def f(sz, b=False): return ImageFont.truetype(FONTB if b else FONT, sz)

# ---- columns: id -> (x0, x1, z0, z1, where, note)
AX = (0.0, 0.23); CX = (11.31, 11.54); DX = (15.14, 15.37); BX = (4.35, 4.95)
COLS = {
    "A1": (*AX, 0.90, 1.50, "W wall under corner window", "corner cantilevers 0.9 to free the CW wrap window"),
    "A2": (*AX, 5.41, 6.01, "W wall, bath 1 / master bath cross wall", ""),
    "A3": (*AX, 9.73, 10.33, "W wall between sit-out B3 and W2", ""),
    "A4": (*AX, 12.95, 13.55, "W wall at unit party wall", ""),
    "A5": (*AX, 17.29, 17.89, "W wall, F bath 1", ""),
    "A6": (*AX, 20.85, 21.45, "W wall, F master bath", ""),
    "A7": (*AX, 26.23, 26.83, "corner of balcony B5", "on the balcony, outside the rooms"),
    "B1": (*BX, 0.00, 0.23, "rear wall pier beside W4", ""),
    "B2": (*BX, 5.595, 5.825, "bath 1 / master bath cross wall at B wall", ""),
    "B3": (*BX, 13.385, 13.615, "unit party wall at B wall", "20 mm proud of the 160 wall: plaster"),
    "B4": (4.50, 4.95, 21.175, 21.405, "end of B wall at F master / storage", "230 x 450; 0.2 m boxed into the storage niche"),
    "B5": (5.72, 5.95, 26.38, 26.83, "F master E wall at the front", "narrows the aisle mouth to 5.27 for 0.45 m"),
    "C1": (*CX, 1.20, 1.80, "C wall at the B1 recess", ""),
    "C2": (*CX, 5.26, 5.86, "C wall, R powder / kitchen", ""),
    "C3": (*CX, 20.99, 21.59, "C wall, F powder / kitchen", ""),
    "C4": (*CX, 26.23, 26.83, "C wall, F utility front corner", ""),
    "D1": (*DX, 0.00, 0.60, "E wall, R guest NE corner", ""),
    "D2": (*DX, 5.41, 6.01, "E wall pier between W9 and W8", ""),
    "D3": (*DX, 21.14, 21.74, "E wall pier between W9 and W8", ""),
    "D4": (*DX, 26.23, 26.83, "E wall, F utility SE corner", ""),
}
CORE = (11.31, W, 11.04, 15.86)
# bay strips (Z ranges) set by line B; 10 bays of 2.52
STRIPS = [(0.0, 0.23), (5.595, 5.825), (13.385, 13.615), (21.175, 21.405)]
def bays():
    out, n = [], 10
    gaps = [(STRIPS[i][1], STRIPS[i + 1][0]) for i in range(3)] + [(STRIPS[3][1], D)]
    for z0, z1 in gaps:
        k = int((z1 - z0 + 1e-6) // 2.52)
        for j in range(k):
            out.append((z0 + j * 2.52, z0 + (j + 1) * 2.52, n)); n -= 1
    return out

# ---- beams on the typical floor: (x0,z0,x1,z1, width, kind)  kind: wall | band | edge
WB = 0.23
BEAMS = [
    (0, 0.115, 4.95, 0.115, WB, "wall"), (11.31, 0.115, W, 0.115, WB, "wall"),
    (4.855, 1.46, 11.42, 1.46, WB, "wall"),
    (0, 5.71, 4.95, 5.71, WB, "wall"), (4.95, 5.71, 11.31, 5.71, 0.9, "band"), (11.42, 5.71, W, 5.71, WB, "wall"),
    (0, 13.5, 7.45, 13.5, WB, "wall"), (7.45, 13.5, 11.31, 13.5, WB, "lobby"),
    (0, 21.44, 4.95, 21.44, WB, "wall"), (4.95, 21.44, 11.31, 21.44, 0.9, "band"), (11.42, 21.44, W, 21.44, WB, "wall"),
    (0, 26.715, 5.95, 26.715, WB, "wall"), (5.95, 26.715, 11.31, 26.715, WB, "edge"), (11.31, 26.715, W, 26.715, WB, "wall"),
    (0.115, 0, 0.115, 26.83, WB, "wall"),
    (4.855, 0, 4.855, 21.44, WB, "wall"), (4.95, 21.44, 5.83, 21.44, WB, "wall"), (5.83, 21.44, 5.83, 26.83, WB, "wall"),
    (11.42, 0, 11.42, 5.71, WB, "wall"), (11.42, 5.71, 11.42, 11.04, WB, "kitchen"),
    (11.42, 15.86, 11.42, 19.8, WB, "wall"), (11.42, 19.8, 11.42, 24.8, WB, "kitchen"), (11.42, 24.8, 11.42, 26.83, WB, "wall"),
    (15.255, 0, 15.255, 26.83, WB, "wall"),
]
BCOL = {"wall": (120, 112, 100), "band": (47, 138, 87), "edge": (120, 112, 100), "lobby": (232, 146, 30), "kitchen": (232, 146, 30)}


def wall_test(im):
    px = im.load()
    def isw(x, y):
        r, g, b = px[x, y]
        return 150 <= r <= 205 and 140 <= g <= 190 and 120 <= b <= 175 and 10 <= r - b <= 45
    return isw


def floor_panel(base, steel):
    ox, oy, s = 330, 335, 42.0
    P = lambda x, z: (ox + x * s, oy + z * s)
    isw = wall_test(base)
    im = base.convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x0, z0, x1, z1, w, k in BEAMS:
        c = BCOL[k]
        if z0 == z1: a, b = P(x0, z0 - w / 2), P(x1, z0 + w / 2)
        else: a, b = P(x0 - w / 2, z0), P(x0 + w / 2, z1)
        d.rectangle([a, b], fill=c + (95 if k == "wall" or k == "edge" else 130,), outline=c + (200,))
    d.rectangle([P(*CORE[:1], CORE[2]) if False else P(CORE[0], CORE[2]), P(CORE[1], CORE[3])], outline=(95, 88, 78, 255), width=4)
    fit = {}
    for cid, (x0, x1, z0, z1, *_r) in COLS.items():
        X0, Y0 = P(x0, z0); X1, Y1 = P(x1, z1)
        pts = [(int(X0 + (X1 - X0) * u / 6), int(Y0 + (Y1 - Y0) * v / 6)) for u in range(1, 6) for v in range(1, 6)]
        fit[cid] = round(100 * sum(isw(*p) or isw(p[0] + 1, p[1]) or isw(p[0], p[1] + 1) for p in pts) / len(pts))
        if steel:
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
            hx, hz = 0.1, 0.1
            d.rectangle([P(cx - hx, cz - hz), P(cx + hx, cz + hz)], fill=(47, 109, 181, 255))
            d.rectangle([X0, Y0, X1, Y1], outline=(47, 109, 181, 160), width=1)
        else:
            d.rectangle([X0, Y0, X1, Y1], fill=(25, 25, 25, 255))
        lx, ly = (X1 + 5, (Y0 + Y1) / 2) if x0 < 7 else (X0 - 5, (Y0 + Y1) / 2)
        anchor = "lm" if x0 < 7 else "rm"
        if cid.startswith("B"): lx, ly, anchor = (X0 + X1) / 2, Y1 + 9, "mt"
        d.text((lx, ly), cid, fill=(25, 25, 25, 255), font=f(13, True), anchor=anchor, stroke_width=3, stroke_fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, lay).convert("RGB").crop((200, 200, 1060, 1520)), fit


def stilt_panel():
    s, m = 42.0, 2.0
    Wp, Hp = int((W + 2 * 1.46 + 2 * m) * s), int((D + 2.68 + 4.02 + 2 * m) * s)
    img = Image.new("RGB", (Wp, Hp), "white"); d = ImageDraw.Draw(img)
    ox, oy = (m + 1.46) * s, (m + 2.68) * s
    P = lambda x, z: (ox + x * s, oy + z * s)
    d.rectangle([P(-1.46, -2.68), P(W + 1.46, D + 4.02)], fill=(238, 242, 232), outline=(30, 30, 30), width=3)
    d.rectangle([P(0, 0), P(W, D)], fill=(244, 243, 240), outline=(60, 60, 60), width=2)
    # aisle and bays
    d.rectangle([P(5.73, 0), P(11.23, D)], fill=(226, 223, 216))
    d.text(P(8.48, 9.0), "AISLE 5.50 clear", fill=(60, 60, 60), font=f(16, True), anchor="mm")
    for z0, z1, n in bays():
        d.rectangle([P(0.23, z0), P(5.73, z1)], fill=(255, 255, 255), outline=(150, 150, 150), width=2)
        tag = "P%d" % n + (" EV" if n in (4, 5) else " V" if n == 1 else "")
        d.text(P(2.98, (z0 + z1) / 2), tag, fill=(30, 50, 90), font=f(15, True), anchor="mm")
    # E strip rooms (re-fitted to the 11.54 C face)
    rooms = [((11.54, 0.3, 13.6, 3.3), "PUMP", (158, 197, 234)), ((13.75, 0.3, 15.14, 3.3), "WC / STORE", (216, 211, 200)),
             ((11.54, 3.5, 15.14, 9.0), "2W + CYCLES", (236, 232, 222)), ((11.54, 9.3, 14.1, 11.0), "LIFT LOBBY", (191, 224, 246)),
             ((12.6, 16.05, 15.14, 19.6), "METER", (246, 220, 154)), ((12.6, 19.8, 15.14, 24.1), "LOUNGE", (217, 207, 240)),
             ((13.0, 24.3, 15.14, 26.6), "LPG", (246, 185, 143)), ((11.6, 15.9, 12.5, D), "", (169, 212, 173))]
    for (x0, z0, x1, z1), t, c in rooms:
        d.rectangle([P(x0, z0), P(x1, z1)], fill=c, outline=(110, 110, 110))
        if t: d.text(P((x0 + x1) / 2, (z0 + z1) / 2), t, fill=(30, 30, 30), font=f(12, True), anchor="mm")
    d.text(P(12.05, 23), "walk", fill=(30, 30, 30), font=f(11), anchor="mm")
    d.rectangle([P(*CORE[:1], CORE[2]) if False else P(CORE[0], CORE[2]), P(CORE[1], CORE[3])], fill=(205, 200, 192), outline=(95, 88, 78), width=5)
    d.text(P(13.3, 13.4), "LIFT + STAIR", fill=(30, 30, 30), font=f(13, True), anchor="mm")
    d.rectangle([P(5.5, D), P(11.23, D + 3.8)], fill=(214, 210, 202)); d.text(P(8.4, D + 2), "RAMP", fill=(40, 40, 40), font=f(13, True), anchor="mm")
    d.rectangle([P(-1.0, 27.9), P(4.0, 30.65)], fill=(251, 230, 230), outline=(200, 60, 60), width=2)
    d.text(P(1.5, 29.3), "TRANSFORMER", fill=(150, 40, 40), font=f(12, True), anchor="mm")
    for cid, (x0, x1, z0, z1, *_r) in COLS.items():
        d.rectangle([P(x0, z0), P(x1, z1)], fill=(25, 25, 25))
        X, Y = P(x1, (z0 + z1) / 2) if x0 < 7 else P(x0, (z0 + z1) / 2)
        if cid.startswith("B"): d.text((P((x0 + x1) / 2, z1)[0], P(0, z1)[1] + 3), cid, fill=(25, 25, 25), font=f(12, True), anchor="mt", stroke_width=3, stroke_fill="white")
        else: d.text((X + (6 if x0 < 7 else -6), Y), cid, fill=(25, 25, 25), font=f(12, True), anchor="lm" if x0 < 7 else "rm", stroke_width=3, stroke_fill="white")
    d.text(P(W / 2, D + 4.6), "ROAD (SSW)", fill=(80, 80, 80), font=f(14, True), anchor="mm")
    return img


def main():
    typ = Image.open(os.path.join(DRW, "AM01_TypFloor_Complete_2026-11-29.jpg")).convert("RGB")
    rcc, fit = floor_panel(typ, False)
    stl, _ = floor_panel(typ, True)
    st = stilt_panel()
    H = 1320
    fitH = lambda im: im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
    panels = [(fitH(st), "STILT: bays re-pitched 2+3+3+2 = 10"), (fitH(rcc), "TYPICAL FLOOR: RCC 230 x 600 in walls"),
              (fitH(stl), "TYPICAL FLOOR: steel SHS 150 (cased 200)")]
    gap, top = 30, 150
    notes = [
        "All 20 columns now sit inside walls on F1-F3 (or on the balcony corner A7). Same count as v1, plus the RC core.",
        "Stilt: W parking row moves 0.23 m east (bays X 0.23-5.73), so A columns sit in the W wall beyond the car noses; aisle stays 5.50.",
        "Line B is the only line tied to the bay strips; it lands on the cross walls at Y 5.71 and 13.50 and the B-wall end at 21.29. 10 cars kept.",
        "Cost 1: B-line spans become 7.79 and 7.94 m. At the stilt the F1 plate is capped at 265 mm (2.40 clear), so it needs a PT flat plate there.",
        "Cost 2: B4 is 230 x 450 and 0.2 m of it is boxed into the F storage niche. Column B5 at the F master front corner narrows the aisle mouth to 5.27 m for 0.45 m (gate is 5.5).",
        "Cost 3: NW wrap window: A1 is held back 0.9 m, so the NW corner cantilevers. Same flag as on the plan (hidden post in a mullion).",
        "Beams: grey = hidden in a wall; green = hall bands B-C (900 x 275, 2.60 clear, unchanged); orange = exposed edge over kitchen / lobby.",
    ]
    sheet = Image.new("RGB", (sum(p.width for p, _ in panels) + gap * 4, H + top + 70 + 30 * len(notes)), "white")
    d = ImageDraw.Draw(sheet)
    d.text((gap, 22), "AM01 framing v2: every column inside a wall", fill=(20, 20, 20), font=f(34, True))
    d.text((gap, 72), "Columns set one by one against the typical floor walls, then checked back against the stilt bays.", fill=(90, 96, 104), font=f(18))
    x = gap
    for im, cap in panels:
        sheet.paste(im, (x, top)); d.text((x, top - 10), cap, fill=(20, 20, 20), font=f(18, True), anchor="lb"); x += im.width + gap
    y = top + H + 30
    for k, t in enumerate(notes):
        d.text((gap, y + k * 30), t, fill=(224, 82, 61) if t.startswith("Cost") else (20, 20, 20), font=f(18, t.startswith("Cost")))
    sheet.save(os.path.join(OUT, "AM01_Framing_InWalls.png"), optimize=True)
    with open(os.path.join(OUT, "columns_v2.csv"), "w") as fh:
        fh.write("id,x0,x1,y0,y1,where,note,pct_in_wall_scan\n")
        for cid, (x0, x1, z0, z1, where, note) in COLS.items():
            fh.write(f"{cid},{x0},{x1},{z0},{z1},{where},{note},{fit[cid]}\n")
    print("bays:", len(bays()), bays())
    print("wall fit %:", fit)


if __name__ == "__main__":
    main()
