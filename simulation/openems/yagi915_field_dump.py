#!/usr/bin/env python3
"""
3-element 915 MHz Yagi-Uda — openEMS FDTD run that dumps the E-field at 915 MHz
on two planes, for field visualisation (see make_field_animation.py).
Geometry and mesh are identical to yagi915_openems.py.

Geometry (same as the printed boom v3.1), units in mm:
  boom along +X (forward = +X), elements along Z, hairpin towards −Y.
  Reflector 161.6 @ x=0, driven element 2 x 70.4 (6 mm gap) @ x=66.1,
  director 136.8 @ x=115.0. Hairpin: Ø1 mm Cu U, legs 6 mm apart,
  HAIRPIN_LEN from the dipole axis to the shorting bar.

Modelling notes
  * Round wires are modelled as PEC square bars with the same equivalent
    radius (a_eq ≈ 0.59·side), so Ø2.26 mm → 1.92 mm bars, Ø1 mm → 0.85 mm.
  * The 50 Ω lumped port spans the 6 mm feed gap.
  * The coax is NOT modelled: this assumes an ideal common-mode choke
    (the measured antenna has one; without it the measurements are not
    meaningful, see docs/tuning.md).
  * The PLA boom is not modelled (εr ≈ 2.7 over ~20 mm of each element
    shifts the resonance down by a few MHz).

Outputs (in ./results/fields):
  E_xz.h5  complex E-field at 915 MHz on the y = 0 plane (E-plane, boom + elements)
  E_xy.h5  complex E-field at 915 MHz on the z = Z_CUT plane (H-plane cut)

Requirements: openEMS + CSXCAD Python bindings, numpy, matplotlib, h5py.
Run:          python3 yagi915_openems.py            (≈ 5–15 min on 2 cores)
"""
import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from CSXCAD import ContinuousStructure
from CSXCAD.SmoothMeshLines import SmoothMeshLines
from openEMS import openEMS
from openEMS.physical_constants import C0

# ------------------------- CONFIGURATION -------------------------
HAIRPIN_LEN = float(os.environ.get("HAIRPIN_LEN", 12.1))   # mm, dipole axis → shorting bar (tune this)
USE_HAIRPIN = os.environ.get("USE_HAIRPIN", "1") == "1"   # "0" → direct feed with the 151.1 mm dipole

F0, FC = 915e6, 200e6     # Gaussian excitation centre / 20 dB corner (Hz)
F_PLOT = (850e6, 980e6)
Z0 = 50.0

X_REF, X_DE, X_DIR = 0.0, 66.1, 115.0
L_REF, L_DIR = 161.6, 136.8
L_DE = 146.8 if USE_HAIRPIN else 151.1
GAP = 6.0
SIDE_EL = 1.92            # mm, square bar equivalent to Ø2.26 mm
SIDE_HP = 0.85            # mm, square bar equivalent to Ø1.0 mm

END_CRITERIA = 1e-4       # −40 dB energy decay
SIM_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim_tmp_field")
DUMP_MARGIN = 160.0        # mm of air around the antenna in the dumped planes
Z_CUT = 30.0              # mm, height of the H-plane cut (above the feed gap)
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "fields")
TAG = f"hp{HAIRPIN_LEN:.1f}" if USE_HAIRPIN else "direct"
# ------------------------------------------------------------------

unit = 1e-3
lam_min = C0/(F0 + FC)/unit                  # mm
max_res = lam_min/20                         # far-field cells (≈ 13 mm)
EDGE_RES = float(os.environ.get("EDGE_RES", 0.6))                              # mm, cell size at metal edges (thirds rule)
AIR = 280.0                                  # mm, antenna → domain edge (≈ λ/2 air + 8-cell PML)
NEAR_RES = float(os.environ.get("NEAR_RES", 2.5))                               # mm, max cell inside the antenna volume


def bar_z(metal, x, y, z0, z1, side, prio=10):
    metal.AddBox([x - side/2, y - side/2, z0], [x + side/2, y + side/2, z1], priority=prio)


def bar_y(metal, x, z, y0, y1, side, prio=10):
    metal.AddBox([x - side/2, y0, z - side/2], [x + side/2, y1, z + side/2], priority=prio)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.exists(SIM_DIR):
        shutil.rmtree(SIM_DIR)

    FDTD = openEMS(EndCriteria=END_CRITERIA)
    FDTD.SetGaussExcite(F0, FC)
    FDTD.SetBoundaryCond(["PML_8"]*6)

    CSX = ContinuousStructure()
    FDTD.SetCSX(CSX)
    mesh = CSX.GetGrid()
    mesh.SetDeltaUnit(unit)

    metal = CSX.AddMetal("PEC")
    s = SIDE_EL
    # reflector and director
    bar_z(metal, X_REF, 0, -L_REF/2, L_REF/2, s)
    bar_z(metal, X_DIR, 0, -L_DIR/2, L_DIR/2, s)
    # driven element (two halves, 6 mm gap)
    half = (L_DE - GAP)/2
    bar_z(metal, X_DE, 0, GAP/2, GAP/2 + half, s)
    bar_z(metal, X_DE, 0, -GAP/2 - half, -GAP/2, s)

    zl = GAP/2 + SIDE_HP/2                   # hairpin legs flush with the gap edges
    if USE_HAIRPIN:
        for sz in (1, -1):
            bar_y(metal, X_DE, sz*zl, -HAIRPIN_LEN - SIDE_HP/2, 0, SIDE_HP)
        bar_z(metal, X_DE, -HAIRPIN_LEN, -zl - SIDE_HP/2, zl + SIDE_HP/2, SIDE_HP)

    # 50 Ω lumped port across the gap
    port = FDTD.AddLumpedPort(1, Z0, [X_DE - s/2, -s/2, -GAP/2], [X_DE + s/2, s/2, GAP/2],
                              "z", 1.0, priority=5)

    # ---------------- mesh ----------------
    # "thirds rule": at every metal edge put one line d/3 inside and one 2d/3
    # outside the metal, so the FDTD conductor has the right effective size.
    boxes = [((X_REF - s/2, X_REF + s/2), (-s/2, s/2), (-L_REF/2, L_REF/2)),
             ((X_DIR - s/2, X_DIR + s/2), (-s/2, s/2), (-L_DIR/2, L_DIR/2)),
             ((X_DE - s/2, X_DE + s/2), (-s/2, s/2), (GAP/2, GAP/2 + half)),
             ((X_DE - s/2, X_DE + s/2), (-s/2, s/2), (-GAP/2 - half, -GAP/2))]
    if USE_HAIRPIN:
        h = SIDE_HP/2
        boxes += [((X_DE - h, X_DE + h), (-HAIRPIN_LEN - h, 0), (zl - h, zl + h)),
                  ((X_DE - h, X_DE + h), (-HAIRPIN_LEN - h, 0), (-zl - h, -zl + h)),
                  ((X_DE - h, X_DE + h), (-HAIRPIN_LEN - h, -HAIRPIN_LEN + h), (-zl - h, zl + h))]
    d = EDGE_RES
    edges = {"x": [], "y": [], "z": []}
    for bx in boxes:
        for ax_name, (lo, hi) in zip("xyz", bx):
            edges[ax_name] += [lo + d/3, lo - 2*d/3, hi - d/3, hi + 2*d/3]
    edges["z"] += [0.0]                                     # centre of the feed gap
    domain = {"x": (X_REF - AIR, X_DIR + AIR), "y": (-AIR, AIR), "z": (-L_REF/2 - AIR, L_REF/2 + AIR)}
    near = {"x": (X_REF - 10, X_DIR + 10), "y": (-HAIRPIN_LEN - 6, 6), "z": (-L_REF/2 - 6, L_REF/2 + 6)}
    for ax_name in "xyz":
        pts = np.unique(np.round(edges[ax_name], 2))
        keep = [pts[0]]
        for p in pts[1:]:                                   # merge lines < 0.15 mm apart
            if p - keep[-1] > 0.15:
                keep.append(p)
        lo, hi = near[ax_name]
        inner = SmoothMeshLines(sorted(keep + [lo, hi]), NEAR_RES, 1.4)
        mesh.AddLine(ax_name, SmoothMeshLines(sorted(set(np.round(list(inner) + list(domain[ax_name]), 3))),
                                              max_res, 1.4))
    print("Mesh cells:", [len(mesh.GetLines(a_)) for a_ in "xyz"])

    # ---------------- field dumps (frequency domain at F0) ----------------
    # E-plane cut (y = 0, contains boom and elements) and H-plane cut (z = Z_CUT)
    dump_xz = CSX.AddDump("E_xz", dump_type=10, frequency=[F0], file_type=1, dump_mode=2)
    dump_xz.AddBox([X_REF - DUMP_MARGIN, 0, -L_REF/2 - DUMP_MARGIN],
                   [X_DIR + DUMP_MARGIN, 0, L_REF/2 + DUMP_MARGIN])
    dump_xy = CSX.AddDump("E_xy", dump_type=10, frequency=[F0], file_type=1, dump_mode=2)
    dump_xy.AddBox([X_REF - DUMP_MARGIN, -DUMP_MARGIN, Z_CUT],
                   [X_DIR + DUMP_MARGIN, DUMP_MARGIN, Z_CUT])

    FDTD.Run(SIM_DIR, cleanup=True, verbose=0)
    for name in ("E_xz.h5", "E_xy.h5"):
        shutil.copy(os.path.join(SIM_DIR, name), os.path.join(OUT_DIR, name))
    shutil.rmtree(SIM_DIR, ignore_errors=True)
    print("Field dumps written to", OUT_DIR)


if __name__ == "__main__":
    main()
