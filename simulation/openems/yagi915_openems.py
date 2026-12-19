#!/usr/bin/env python3
"""
3-element 915 MHz Yagi-Uda with hairpin (beta) match — openEMS FDTD model.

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

Outputs (in ./results, <tag> = hp<length> or "direct"):
  oems_s11_<tag>.png, oems_smith_<tag>.png, oems_pattern_<tag>.png, oems_sweep_<tag>.csv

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
SIM_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim_tmp")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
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

    nf2ff = FDTD.CreateNF2FFBox()

    FDTD.Run(SIM_DIR, cleanup=True, verbose=0)

    # ---------------- port results ----------------
    f = np.linspace(F_PLOT[0], F_PLOT[1], 261)
    port.CalcPort(SIM_DIR, f)
    s11 = port.uf_ref/port.uf_inc
    zin = port.uf_tot/port.if_tot
    p_acc = 0.5*np.real(port.uf_tot*np.conj(port.if_tot))
    vswr = (1 + abs(s11))/(1 - abs(s11))
    s11_db = 20*np.log10(abs(s11))

    k0 = np.argmin(abs(f - F0))
    kmin = np.argmin(abs(s11))
    print(f"[{TAG}] min |S11| = {s11_db[kmin]:.1f} dB at {f[kmin]/1e6:.1f} MHz")
    for fx in (902e6, 915e6, 928e6):
        k = np.argmin(abs(f - fx))
        print(f"[{TAG}] {fx/1e6:.0f} MHz: Zin = {zin[k].real:.1f}{zin[k].imag:+.1f}j  "
              f"S11 = {s11_db[k]:.1f} dB  VSWR = {vswr[k]:.2f}")

    with open(os.path.join(OUT_DIR, f"oems_sweep_{TAG}.csv"), "w") as fh:
        fh.write("f_MHz,Zin_re,Zin_im,S11_dB,VSWR\n")
        for k in range(len(f)):
            fh.write(f"{f[k]/1e6:.2f},{zin[k].real:.3f},{zin[k].imag:.3f},{s11_db[k]:.3f},{vswr[k]:.4f}\n")

    # ---------------- far field at F0 ----------------
    # full sphere (needed for a correct Prad / Dmax integration)
    th_s, ph_s = np.arange(0.0, 181.0, 3.0), np.arange(0.0, 360.0, 3.0)
    sph = nf2ff.CalcNF2FF(SIM_DIR, F0, th_s, ph_s, center=[X_DE*unit, 0, 0],
                          outfile="nf2ff_sphere.h5", read_cached=False)
    Dmax_lin, Prad = sph.Dmax[0], sph.Prad[0]
    Dmax = 10*np.log10(Dmax_lin)
    eff = Prad/p_acc[k0]
    print(f"[{TAG}] Directivity = {Dmax:.2f} dBi, radiated/accepted power = {eff:.3f}")

    def cut(theta, phi, name):
        r = nf2ff.CalcNF2FF(SIM_DIR, F0, theta, phi, center=[X_DE*unit, 0, 0],
                            outfile=name, read_cached=False)
        E = r.E_norm[0]
        return 20*np.log10(E/np.max(sph.E_norm[0])) + Dmax        # dBi, same normalisation

    th = np.arange(0.0, 181.0, 2.0)
    ecut = cut(th, [0.0, 180.0], "nf2ff_E.h5")                    # XZ plane (E-plane)
    # angle in the plane measured from +X (forward): phi=0 → 90-θ, phi=180 → 90+θ
    e_ang = np.concatenate([90 - th, 90 + th[::-1]])
    e_dbi = np.concatenate([ecut[:, 0], ecut[::-1, 1]])
    ph = np.arange(0.0, 361.0, 2.0)
    h_dbi = cut([90.0], ph, "nf2ff_H.h5")[0, :]                   # XY plane (H-plane)
    fb = h_dbi[0] - h_dbi[np.argmin(abs(ph - 180))]
    print(f"[{TAG}] Forward directivity = {h_dbi[0]:.2f} dBi, F/B = {fb:.1f} dB")
    theta = e_ang  # for plotting

    # ---------------- plots ----------------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(f/1e6, s11_db)
    ax.axvspan(902, 928, color="0.9", zorder=0)
    ax.set_xlabel("Frequency (MHz)"); ax.set_ylabel("|S11| (dB)"); ax.grid(True, alpha=0.4)
    ax.set_title(f"openEMS FDTD — 915 MHz Yagi ({'hairpin %.1f mm' % HAIRPIN_LEN if USE_HAIRPIN else 'direct feed'})")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, f"oems_s11_{TAG}.png"), dpi=150)

    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    t = np.linspace(0, 2*np.pi, 400)
    ax.plot(np.cos(t), np.sin(t), "k", lw=0.8)
    for r in (0.2, 0.5, 1, 2, 5):
        c, rad = r/(1 + r), 1/(1 + r)
        ax.plot(c + rad*np.cos(t), rad*np.sin(t), color="0.75", lw=0.5)
    for x in (0.2, 0.5, 1, 2, 5):
        for sg in (1, -1):
            zz = 1j*sg*x + np.logspace(-3, 3, 400)
            g = (zz - 1)/(zz + 1); ax.plot(g.real, g.imag, color="0.75", lw=0.5)
    ax.axhline(0, color="0.75", lw=0.5)
    ax.plot(s11.real, s11.imag); ax.plot(s11[k0].real, s11[k0].imag, "o")
    ax.set_aspect("equal"); ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.axis("off")
    ax.set_title(f"openEMS S11 {F_PLOT[0]/1e6:.0f}–{F_PLOT[1]/1e6:.0f} MHz (dot = 915 MHz)")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, f"oems_smith_{TAG}.png"), dpi=150)

    fig = plt.figure(figsize=(10, 5))
    a = fig.add_subplot(1, 2, 1, projection="polar")
    a.plot(np.radians(e_ang), np.clip(e_dbi, -30, None))
    a.set_rlim(-30, 10); a.set_theta_zero_location("E"); a.set_title("E-plane (contains the elements)", fontsize=10)
    a = fig.add_subplot(1, 2, 2, projection="polar")
    a.plot(np.radians(ph), np.clip(h_dbi, -30, None))
    a.set_rlim(-30, 10); a.set_theta_zero_location("E"); a.set_title("H-plane (perpendicular to elements)", fontsize=10)
    fig.suptitle(f"openEMS directivity at 915 MHz (dBi), boom along 0° — Dmax {Dmax:.1f} dBi, F/B {fb:.1f} dB")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, f"oems_pattern_{TAG}.png"), dpi=150)

    shutil.rmtree(SIM_DIR, ignore_errors=True)
    print("Results written to", OUT_DIR)


if __name__ == "__main__":
    main()
