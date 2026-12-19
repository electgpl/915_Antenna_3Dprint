#!/usr/bin/env python3
"""Mechanical assembly drawing — 915 MHz Yagi, printed boom v3.1 (A3 landscape, mm).

Generates assembly_drawing_v3.1.pdf / .png next to this script.
All dimensions come from hardware/boom/yagi915_boom.scad (v3.1).
Requirements: pip install matplotlib numpy
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------- parameters (same as the .scad v3.1) ----------------
x_ref, x_de, x_dir = 0.0, 66.1, 115.0
L_ref, L_dir = 161.6, 136.8
L_de_hp, L_de_dir = 146.8, 151.1
gap = 6.0
d_w, hole_d = 2.26, 2.51
bw, bh = 12.0, 22.0
x0, x1 = -40.0, 127.0
blen = x1 - x0
pocket_x, pocket_h = 10.0, 10.0
hp_len = 12.1
slot_w, neck_w, neck_len, seat_d = 2.51, 2.06, 0.8, 2.51
choke_D, choke_x = 17.6, 48.0
m4 = [-34.0, -16.0]; m4_d = 4.4
tie_w, tie_t = 4.5, 2.0
mast_tie_x, tie_y = -25.0, 3.4
coax_tie = [22.0, 48.0]
zc = bh / 2

LW_OBJ, LW_THIN = 0.6, 0.25
FS, FSs = 6.5, 5.5
C_DIM = "#1a4fa0"

fig = plt.figure(figsize=(420/25.4, 297/25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 420); ax.set_ylim(0, 297)
ax.set_aspect("equal"); ax.axis("off")


# ---------------- helpers ----------------
def T(view):  # model → sheet transform
    ox, oy, s = view
    return lambda x, y: (ox + s*x, oy + s*y)


def rect(t, x, y, w, h, **kw):
    a = t(x, y); b = t(x+w, y+h)
    kw.setdefault("lw", LW_OBJ); kw.setdefault("fill", False); kw.setdefault("ec", "k")
    ax.add_patch(Rectangle(a, b[0]-a[0], b[1]-a[1], **kw))


def line(t, pts, **kw):
    kw.setdefault("lw", LW_OBJ); kw.setdefault("color", "k")
    p = np.array([t(*q) for q in pts]); ax.plot(p[:, 0], p[:, 1], **kw)


def circ(t, x, y, d, s, **kw):
    kw.setdefault("lw", LW_OBJ); kw.setdefault("fill", False)
    ax.add_patch(Circle(t(x, y), d*s/2, **kw))


def center(t, pts):
    line(t, pts, lw=LW_THIN, color="0.35", ls=(0, (8, 2, 1.5, 2)))


def hidden(t, x, y, w, h):
    rect(t, x, y, w, h, lw=LW_THIN, ls=(0, (3, 1.5)), ec="0.4")


def arrow(a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>", lw=0.35,
                color=C_DIM, mutation_scale=5, shrinkA=0, shrinkB=0))


def dim_h(t, xa, xb, y_obj, off, txt, y_obj_b=None):
    pa = t(xa, y_obj); pb = t(xb, y_obj if y_obj_b is None else y_obj_b)
    yd = (max(pa[1], pb[1]) if off > 0 else min(pa[1], pb[1])) + off
    for p in (pa, pb):
        ax.plot([p[0], p[0]], [p[1] + np.sign(off)*0.8, yd + np.sign(off)*1.2], lw=LW_THIN, color=C_DIM)
    arrow((pa[0], yd), (pb[0], yd))
    ax.text((pa[0]+pb[0])/2, yd + (0.8 if off > 0 else -0.8), txt, fontsize=FSs,
            color=C_DIM, ha="center", va="bottom" if off > 0 else "top")


def dim_v(t, ya, yb, x_obj, off, txt, x_obj_b=None, rot=90, tpos=0.5):
    pa = t(x_obj, ya); pb = t(x_obj if x_obj_b is None else x_obj_b, yb)
    xd = (max(pa[0], pb[0]) if off > 0 else min(pa[0], pb[0])) + off
    for p in (pa, pb):
        ax.plot([p[0] + np.sign(off)*0.8, xd + np.sign(off)*1.2], [p[1], p[1]], lw=LW_THIN, color=C_DIM)
    arrow((xd, pa[1]), (xd, pb[1]))
    ax.text(xd + (-0.8 if off < 0 else 0.8), pa[1] + (pb[1]-pa[1])*tpos, txt, fontsize=FSs,
            color=C_DIM, rotation=rot, ha="right" if off < 0 else "left", va="center")


def label(xy, txt, to=None, fs=FSs, **kw):
    if to is None:
        ax.text(*xy, txt, fontsize=fs, **kw)
    else:
        ax.annotate(txt, xy=to, xytext=xy, fontsize=fs, ha=kw.get("ha", "left"), va="center",
                    arrowprops=dict(arrowstyle="-|>", lw=0.35, color="k", mutation_scale=4))


def balloon(xy, n, to):
    ax.annotate(str(n), xy=to, xytext=xy, fontsize=FSs, ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec="k", lw=0.4),
                arrowprops=dict(arrowstyle="-", lw=0.35, color="k"))


def title(xy, txt, sub):
    ax.text(*xy, txt, fontsize=8.5, weight="bold")
    ax.text(xy[0], xy[1]-3.6, sub, fontsize=FSs, style="italic", color="0.25")


# ---------------- frame ----------------
ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=1.0))
for i in range(8):
    ax.text(10 + 25 + 50*i, 288.5, str(i+1), fontsize=5, ha="center")

# =====================================================================
# VIEW 1 — SIDE (from the −Y face), scale 1:1
# =====================================================================
v1 = T((62.0, 160.0, 1.0))
title((18, 280), "VIEW 1 — SIDE (from −Y face)  SCALE 1:1",
      "Elements vertical; driven element shown with hairpin (146.8). The hairpin U points towards the viewer")
rect(v1, x0, 0, blen, bh)
rect(v1, x_de - pocket_x/2, zc - pocket_h/2, pocket_x, pocket_h)
for x in coax_tie + [mast_tie_x]:
    hidden(v1, x - tie_w/2, 0, tie_w, bh)
for x in m4:
    hidden(v1, x - m4_d/2, 0, m4_d, bh)


def elem(x, L, split=False):
    if not split:
        rect(v1, x - d_w/2, zc - L/2, d_w, L, lw=0.4, fc="0.75", fill=True)
    else:
        h = (L - gap)/2
        rect(v1, x - d_w/2, zc + gap/2, d_w, h, lw=0.4, fc="0.75", fill=True)
        rect(v1, x - d_w/2, zc - gap/2 - h, d_w, h, lw=0.4, fc="0.75", fill=True)
    center(v1, [(x, zc - L/2 - 3), (x, zc + L/2 + 3)])


elem(x_ref, L_ref); elem(x_dir, L_dir); elem(x_de, L_de_hp, split=True)
line(v1, [(x_de, zc - gap/2), (x_de, zc + gap/2)], lw=1.2, color="#b5651d")
center(v1, [(x0 - 4, zc), (x1 + 4, zc)])
dim_h(v1, x_ref, x_de, bh, 9, "66.1")
dim_h(v1, x_de, x_dir, bh, 9, "48.9")
dim_h(v1, x_ref, x_dir, bh, 17, "115.0")
dim_h(v1, x0, x_ref, 0, -6, "40.0")
dim_h(v1, x_dir, x1, 0, -6, "12.0")
dim_h(v1, x0, x1, 0, -13, "167.0  (overall boom length)")
dim_v(v1, 0, bh, x1, 5, "22.0")
dim_v(v1, zc - L_ref/2, zc + L_ref/2, x_ref, -48, "Reflector 161.6", tpos=0.78)
dim_v(v1, zc - L_dir/2, zc + L_dir/2, x_dir, 20, "Director 136.8", tpos=0.78)
dim_v(v1, zc - L_de_hp/2, zc + L_de_hp/2, x_de, -10, "DE 146.8 (hairpin) / 151.1 (direct)", tpos=0.86)
dim_v(v1, zc + gap/2, zc + L_de_hp/2, x_de, 6, "70.4", tpos=0.7)
dim_v(v1, zc - L_de_hp/2, zc - gap/2, x_de, 6, "70.4", tpos=0.3)
label(v1(x_dir + 4, zc + L_dir/2 + 6), "All elements centred\non the boom axis (Z = 11)")
balloon(v1(x_ref - 14, zc + 60), 2, v1(x_ref, zc + 60))
balloon(v1(x_de + 14, zc + 50), 3, v1(x_de, zc + 50))
balloon(v1(x_dir - 12, zc - 50), 4, v1(x_dir, zc - 50))
balloon(v1(x0 + 15, bh + 14), 1, v1(x0 + 15, bh))
balloon(v1(x_de + 16, zc - 18), 5, v1(x_de + 0.5, zc - 1))
ax.add_patch(Circle(v1(x_de, zc), 13, fill=False, lw=0.4, ls="--"))
ax.text(*v1(x_de + 9, zc + 10), "DET. A / B / C", fontsize=FSs, weight="bold")

# =====================================================================
# VIEW 2 — TOP (+Z face), scale 1:1
# =====================================================================
v2 = T((62.0, 50.0, 1.0))
title((18, 84), "VIEW 2 — TOP  SCALE 1:1", "+Y face towards the top of the sheet; choke spool as phantom line")
rect(v2, x0, -bw/2, blen, bw)
for x in (x_ref, x_dir):
    circ(v2, x, 0, hole_d, 1); circ(v2, x, 0, hole_d + 1.2, 1, lw=LW_THIN)
circ(v2, x_de, 0, seat_d, 1)
line(v2, [(x_de - slot_w/2, 2.05), (x_de - slot_w/2, bw/2 - 1), (x_de - slot_w/2 - 1, bw/2)])
line(v2, [(x_de + slot_w/2, 2.05), (x_de + slot_w/2, bw/2 - 1), (x_de + slot_w/2 + 1, bw/2)])
for x in m4:
    circ(v2, x, 0, m4_d, 1)
for sy in (-1, 1):
    rect(v2, mast_tie_x - tie_w/2, sy*tie_y - tie_t/2, tie_w, tie_t)
for x in coax_tie:
    rect(v2, x - tie_w/2, tie_y - tie_t/2, tie_w, tie_t)
hidden(v2, x_de - pocket_x/2, -bw/2, pocket_x, bw)
ax.add_patch(Circle(v2(choke_x, bw/2 + choke_D/2), choke_D/2, fill=False, lw=0.4,
                    ls=(0, (6, 2, 1, 2)), ec="0.35"))
line(v2, [(x_de, 1.5), (x_de, bw/2 + 9), (choke_x + 6, bw/2 + 13)], lw=1.4, color="0.55")
line(v2, [(x_de - 0.6, 0), (x_de - 0.6, -hp_len)], lw=0.8, color="#b5651d")
center(v2, [(x0 - 4, 0), (x1 + 4, 0)])
ax.text(*v2((x_de + x_dir)/2 + 1, 0), "ELECTGPL 915 (0.6 deep engraving)", fontsize=4.5,
        ha="center", va="center", color="0.4")
dim_h(v2, x0, m4[0], -bw/2, -5, "6.0")
dim_h(v2, m4[0], m4[1], -bw/2, -5, "18.0")
dim_h(v2, x0, mast_tie_x, bw/2, 4, "15.0")
dim_h(v2, x_ref, coax_tie[0], bw/2, 4, "22.0")
dim_h(v2, coax_tie[0], coax_tie[1], bw/2, 4, "26.0")
dim_h(v2, x_de - pocket_x/2, x_de + pocket_x/2, -bw/2, -5, "10.0")
dim_v(v2, -bw/2, bw/2, x1, 5, "12.0")
label(v2(-44, -15.5), "2x Ø4.4 through (M4)", to=v2(m4[0], -2.2))
label(v2(-14, -19), "Mast cable-tie slots 4.5x2", to=v2(mast_tie_x, -tie_y - 1))
label(v2(24, -15.5), "2x Ø2.51 through, 0.6 chamfer", to=v2(x_ref + 1.2, -1.2))
label(v2(-20, 26), "Coax / choke cable-tie slots 4.5x2 (+Y side)", to=v2(coax_tie[1] - 2, tie_y + 1))
label(v2(80, 22), "Snap-in keyhole for DE (DET. B)", to=v2(x_de + 1.3, bw/2 - 1))
label(v2(80, -16), "Hairpin U towards −Y", to=v2(x_de - 0.6, -9))
ax.text(*v2(choke_x, bw/2 + choke_D/2), "Choke\n(spool)", fontsize=4.5, ha="center", va="center", color="0.35")
balloon(v2(choke_x + 14, bw/2 + 19), 7, v2(choke_x + 6, bw/2 + 14))

# =====================================================================
# DETAIL A — Y-Z SECTION through the DE axis (X = 66.1), scale 3:1
# =====================================================================
sA = 3.0; vA = T((300.0, 190.0, sA))
title((248, 280), "DETAIL A — SECTION THROUGH THE DIPOLE AXIS  SCALE 3:1",
      "Plane X = 66.1, looking from the director. Coax towards +Y, hairpin towards −Y")
z1, z2 = zc - pocket_h/2, zc + pocket_h/2
for (za, zb) in ((0, z1), (z2, bh)):
    ax.add_patch(Polygon([vA(-bw/2, za), vA(-seat_d/2, za), vA(-seat_d/2, zb), vA(-bw/2, zb)],
                 fc="#dfe6f0", ec="k", lw=LW_OBJ, hatch="////"))
    ax.add_patch(Polygon([vA(seat_d/2, za), vA(bw/2, za), vA(bw/2, zb), vA(seat_d/2, zb)],
                 fc="#f2f4f7", ec="k", lw=LW_THIN))   # slot wall, seen beyond the cut
line(vA, [(-bw/2, z1), (-bw/2, z2)], lw=LW_THIN, ls=(0, (4, 2)), color="0.4")
line(vA, [(bw/2, z1), (bw/2, z2)], lw=LW_THIN, ls=(0, (4, 2)), color="0.4")
for sz in (1, -1):
    zt = zc + sz*gap/2; zend = bh + 6 if sz > 0 else -6
    lo, hi = sorted((zt, zend))
    rect(vA, -d_w/2, lo, d_w, hi - lo, fc="0.7", fill=True, lw=0.4)
line(vA, [(0, zc + gap/2), (-hp_len, zc + gap/2), (-hp_len, zc - gap/2), (0, zc - gap/2)],
     lw=1.35, color="#b5651d", solid_capstyle="round")
line(vA, [(bw/2 + 6, zc), (1.6, zc)], lw=3.4, color="0.25")
line(vA, [(1.6, zc + 0.3), (d_w/2, zc + gap/2)], lw=0.8, color="#c0392b")
line(vA, [(1.6, zc - 0.3), (d_w/2, zc - gap/2)], lw=0.8, color="0.1")
center(vA, [(0, -8), (0, bh + 8)]); center(vA, [(-hp_len - 3, zc), (bw/2 + 10, zc)])
dim_h(vA, -bw/2, bw/2, bh, 6, "12.0")
dim_v(vA, 0, bh, bw/2, 30, "22.0", tpos=0.82)
dim_v(vA, z1, z2, bw/2, 9, "10.0 window", tpos=0.78)
dim_v(vA, zc - gap/2, zc + gap/2, -hp_len, -5, "6.0")
dim_h(vA, -hp_len, 0, 0, -7, "12.1 nominal → tune with VNA")
dim_h(vA, -bw/2, 0, 0, -14, "6.0 (visible from)")
label(vA(-bw/2 - 3, bh + 5), "Ø2.51 seat + neck (DET. B)", to=vA(0, bh - 3), ha="right")
label(vA(bw/2 + 4, zc + 9), "RG-174 coax\ncentre → upper DE\nbraid → lower DE", to=vA(bw/2 + 3, zc + 0.5))
label(vA(-hp_len - 2, zc + 10), "Hairpin Cu Ø1", to=vA(-hp_len, zc + 2), ha="right")
ax.text(*vA(-bw/2 - 4, bh + 1), "−Y", fontsize=FSs, ha="right"); ax.text(*vA(bw/2 + 1, bh + 1), "+Y", fontsize=FSs)
ax.text(*vA(bw/2 + 0.4, bh - 5.5), "slot\n(beyond)", fontsize=FSs - 1, color="0.35")
balloon(vA(-bw/2 - 12, bh + 2), 3, vA(-0.5, bh + 4))
balloon(vA(-hp_len - 4, zc - 9), 5, vA(-hp_len, zc - 2))
balloon(vA(bw/2 + 9, zc - 6), 6, vA(bw/2 + 5, zc))

# =====================================================================
# DETAIL B — KEYHOLE (top view), scale 5:1
# =====================================================================
sB = 5.0; vB = T((380.0, 218.0, sB))
title((352, 270), "DETAIL B — KEYHOLE  SCALE 5:1", "Snap-in slot for the DE (through in Z)")
ax.text(352, 260, "Interference 0.2 → adjust neck_int\n(0.1 if too tight / 0.3 if loose)", fontsize=FSs - 0.6, va="top")
line(vB, [(-4.5, bw/2), (-slot_w/2 - 1, bw/2), (-slot_w/2, bw/2 - 1), (-slot_w/2, 2.05),
          (-neck_w/2, 2.05), (-neck_w/2, 1.23)])
line(vB, [(4.5, bw/2), (slot_w/2 + 1, bw/2), (slot_w/2, bw/2 - 1), (slot_w/2, 2.05),
          (neck_w/2, 2.05), (neck_w/2, 1.23)])
th = np.linspace(np.radians(66), np.radians(360 + 114), 80)
p = np.array([vB(seat_d/2*np.cos(a), seat_d/2*np.sin(a)) for a in th]); ax.plot(p[:, 0], p[:, 1], lw=LW_OBJ, color="k")
line(vB, [(-4.5, bw/2), (-4.5, -2.5)], lw=LW_THIN, ls=(0, (6, 2)))
line(vB, [(4.5, bw/2), (4.5, -2.5)], lw=LW_THIN, ls=(0, (6, 2)))
center(vB, [(0, -3), (0, bw/2 + 1.5)])
dim_h(vB, -slot_w/2, slot_w/2, 4.2, 0.1, "")
ax.text(*vB(slot_w/2 + 0.4, 4.0), "2.51", fontsize=FSs, color=C_DIM)
ax.text(*vB(neck_w/2 + 0.4, 1.7), "neck 2.06 x 0.8", fontsize=FSs, color=C_DIM)
ax.text(*vB(seat_d/2 + 0.6, -0.4), "Ø2.51 seat", fontsize=FSs, color=C_DIM)
ax.text(*vB(slot_w/2 + 1.3, bw/2 + 0.3), "45° lead-in", fontsize=FSs, color=C_DIM)
dim_v(vB, 0, bw/2, -4.5, -4, "6.0")

# =====================================================================
# DETAIL C — −Y FACE (through window), scale 1.5:1
# =====================================================================
sC = 1.5; vC = T((390.0 - sC*x_de, 142.0, sC))
title((352, 190), "DETAIL C — −Y FACE  SCALE 1.5:1", "Through window; hairpin U visible")
rect(vC, x_de - 12, 0, 24, bh)
rect(vC, x_de - pocket_x/2, z1, pocket_x, pocket_h, fc="white", fill=True)
for sz in (1, -1):
    z0_ = zc + sz*gap/2; ze = bh + 3 if sz > 0 else -3
    lo, hi = sorted((z0_, ze)); rect(vC, x_de - d_w/2, lo, d_w, hi - lo, fc="0.7", fill=True, lw=0.4)
line(vC, [(x_de, zc - gap/2), (x_de, zc + gap/2)], lw=1.2, color="#b5651d")
dim_h(vC, x_de - pocket_x/2, x_de + pocket_x/2, bh, 5, "10.0")
dim_v(vC, z1, z2, x_de - 12, -4, "10.0")
dim_v(vC, 0, z1, x_de - 12, -11, "6.0")

# =====================================================================
# BILL OF MATERIALS
# =====================================================================
bx, by = 248, 128
ax.text(bx, by, "BILL OF MATERIALS", fontsize=8, weight="bold")
rows = [("Item", "Qty", "Description", "Size / note"),
        ("1", "1", "Printed boom (yagi915_boom v3.1)", "167x12x22; 4 walls, 25 % gyroid"),
        ("2", "1", "Reflector — RG-213 centre conductor", "Ø2.26 x 161.6"),
        ("3", "2", "DE half — RG-213 centre conductor", "Ø2.26 x 70.4 each (6.0 gap)"),
        ("4", "1", "Director — RG-213 centre conductor", "Ø2.26 x 136.8"),
        ("5", "1", "Hairpin (U) — Ø1 mm Cu wire", "legs 6 apart; final length by VNA"),
        ("6", "1", "RG-174 coax + SMA connector", "exits +Y, on the symmetry plane"),
        ("7", "1", "Choke: printed spool rg174_choke_spool", "1.75–2.5 turns RG-174; slot x=48 (+Y)"),
        ("8", "2", "M4 screw + nut + washer (or nylon)", "mast bracket"),
        ("9", "4", "Cable ties 2.5 mm", "choke, coax and mast"),
        ("10", "—", "Two-part epoxy", "DE window, after tuning")]
cw = [9, 9, 72, 72]; rh = 4.4
for i, r in enumerate(rows):
    y = by - 4 - rh*(i + 1); x = bx
    for j, c in enumerate(r):
        ax.add_patch(Rectangle((x, y), cw[j], rh, fill=(i == 0), fc="0.88", lw=0.3, ec="k"))
        ax.text(x + 1.2, y + rh/2, c, fontsize=FSs - 0.4, va="center", weight="bold" if i == 0 else "normal")
        x += cw[j]

# =====================================================================
# ASSEMBLY SEQUENCE AND NOTES
# =====================================================================
ax.text(248, 73, "ASSEMBLY SEQUENCE", fontsize=8, weight="bold")
steps = [
    "1. Straighten and tin the RG-213 conductor; cut elements to size; centre reflector and director.",
    "2. OUTSIDE the boom: solder DE halves (6.0 gap), coax (centre up / braid down) and a long-legged U.",
    "3. Insert the assembly from +Y, U first, until it clicks into the seat (the U pops out on −Y).",
    "4. Wind the choke on the spool (axis Z) and tie it to the slot at x = 48, +Y face.",
    "5. VNA tuning: U length → Re(Z) = 50 Ω; touch-the-cable test (S11 must not move).",
    "6. Solder the final U shorting bar (−Y side) and fill the window with epoxy.",
]
for i, s_ in enumerate(steps):
    ax.text(248, 68.5 - i*3.3, s_, fontsize=FSs - 0.5)

nx, ny = 18, 21
ax.text(nx, ny + 4, "NOTES:", fontsize=6.5, weight="bold")
notes = ["Dimensions in mm. X origin on the reflector axis. General tolerance ±0.3 (printed); element lengths ±0.5. Hidden: dashed.",
         "NEC-2 (free space, Cu): G = 7.7 dBi, F/B ≈ 28 dB, VSWR ≤ 1.37 over 902–928 MHz with hairpin.",
         "MEASURED (prototype, with choke): minimum at 915 MHz, S11 = −27.7 dB, Z = 49 + j3.5 Ω (VSWR ≈ 1.08)."]
for i, n in enumerate(notes):
    ax.text(nx, ny - i*3.3, n, fontsize=FSs - 0.3)

# =====================================================================
# TITLE BLOCK
# =====================================================================
rx, ry, rw, rhh = 248, 12, 160, 28
ax.add_patch(Rectangle((rx, ry), rw, rhh, fill=False, lw=0.8))
for yy in (ry + 9, ry + 18):
    ax.plot([rx, rx + rw], [yy, yy], lw=0.4, color="k")
ax.plot([rx + 100, rx + 100], [ry, ry + rhh], lw=0.4, color="k")
ax.text(rx + 2, ry + 22, "3-EL. YAGI 915 MHz — PRINTED BOOM v3.1", fontsize=8.5, weight="bold")
ax.text(rx + 2, ry + 12.5, "Mechanical assembly drawing — snap-in DE + hairpin", fontsize=6.5)
ax.text(rx + 2, ry + 3.5, "ELECTGPL — S. Caccavallo", fontsize=6.5)
ax.text(rx + 102, ry + 22, "Format: A3", fontsize=6)
ax.text(rx + 102, ry + 12.5, "Scales: 1:1 / 3:1 / 5:1 / 1.5:1", fontsize=6)
ax.text(rx + 102, ry + 3.5, "Rev. v3.1   Sheet 1/1", fontsize=6)

fig.savefig(os.path.join(OUT, "assembly_drawing_v3.1.pdf"))
fig.savefig(os.path.join(OUT, "assembly_drawing_v3.1.png"), dpi=220)
print("ok")
