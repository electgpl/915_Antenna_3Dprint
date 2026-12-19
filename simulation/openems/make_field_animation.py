#!/usr/bin/env python3
"""
Animate the simulated E-field of the 915 MHz Yagi (output of yagi915_field_dump.py).

The FDTD run stores the complex phasor E(r) at 915 MHz on two planes. The
instantaneous field is Re{E(r)·e^(jφ)}, so sweeping φ over 0..2π gives one
RF period, which loops seamlessly. The dominant component Ez (parallel to the
elements) is shown with a signed, compressed colour scale (sign·|E|^GAMMA) so
that the radiated wavefronts stay visible next to the strong near field.

Outputs (in ../../images/video): yagi915_efield.mp4 (1920x1080, 30 fps) and a still PNG.
Requirements: numpy scipy matplotlib h5py, ffmpeg in PATH.
"""
import os
import shutil
import subprocess
import numpy as np
import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.interpolate import RegularGridInterpolator

# ------------------------- CONFIGURATION -------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
FIELD_DIR = os.path.join(HERE, "results", "fields")
OUT_DIR = os.path.join(HERE, "..", "..", "images", "video")
FRAMES_PER_CYCLE = 48          # one RF period
CYCLES = 6                     # loops in the final video
FPS = 30
GAMMA = 0.35                   # colour compression exponent
GRID = 1.0                     # mm, resampling step
Z_CUT = 30.0                   # mm, must match yagi915_field_dump.py
# antenna geometry (mm), same as the model
X_REF, X_DE, X_DIR = 0.0, 66.1, 115.0
L_REF, L_DE, L_DIR, GAP = 161.6, 146.8, 136.8, 6.0
HAIRPIN_LEN = 12.1
# ------------------------------------------------------------------


def load(name, axes):
    with h5py.File(os.path.join(FIELD_DIR, name), "r") as f:
        e = f["FieldData/FD/f0"][()]                       # (3, nx, ny, nz)
        m = [f["Mesh/" + a][()]*1e3 for a in "xyz"]        # mm
    ez = np.squeeze(e[2])                                  # (n_a, n_b) for the 2 in-plane axes
    a, b = [m["xyz".index(c)] for c in axes]
    ga = np.arange(a[0], a[-1], GRID); gb = np.arange(b[0], b[-1], GRID)
    A, B = np.meshgrid(ga, gb, indexing="ij")
    re = RegularGridInterpolator((a, b), ez.real)((A, B))
    im = RegularGridInterpolator((a, b), ez.imag)((A, B))
    return ga, gb, re + 1j*im


def compress(x, ref):
    return np.sign(x)*(np.abs(x)/ref)**GAMMA


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    xz_x, xz_z, E_xz = load("E_xz.h5", "xz")
    xy_x, xy_y, E_xy = load("E_xy.h5", "xy")
    # common reference: 99.5th percentile of |E| in the E-plane, away from the conductors
    ref = np.percentile(np.abs(E_xz), 99.5)

    tmp = os.path.join(HERE, "frames_tmp")
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    plt.rcParams.update({"font.size": 13, "text.color": "w", "axes.labelcolor": "w",
                         "xtick.color": "w", "ytick.color": "w"})
    for k in range(FRAMES_PER_CYCLE):
        ph = np.exp(1j*2*np.pi*k/FRAMES_PER_CYCLE)
        fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor="#0e1117")
        fig.suptitle("915 MHz 3-element Yagi — openEMS FDTD, instantaneous Ez field",
                     fontsize=22, color="w", y=0.965)
        # E-plane (x-z)
        ax = fig.add_axes([0.04, 0.10, 0.44, 0.78], facecolor="#0e1117")
        ax.imshow(compress((E_xz*ph).real, ref).T, origin="lower", cmap="RdBu_r", vmin=-1, vmax=1,
                  extent=[xz_x[0], xz_x[-1], xz_z[0], xz_z[-1]], interpolation="bilinear")
        for x, L in ((X_REF, L_REF), (X_DIR, L_DIR)):
            ax.plot([x, x], [-L/2, L/2], color="#e0a060", lw=3)
        h = (L_DE - GAP)/2
        ax.plot([X_DE, X_DE], [GAP/2, GAP/2 + h], color="#e0a060", lw=3)
        ax.plot([X_DE, X_DE], [-GAP/2 - h, -GAP/2], color="#e0a060", lw=3)
        ax.set_title("E-plane (contains the elements)", color="w", fontsize=16)
        ax.set_xlabel("x (mm) — boom axis, forward →"); ax.set_ylabel("z (mm)")
        ax.set_aspect("equal")
        # H-plane cut (x-y) at z = Z_CUT
        ax2 = fig.add_axes([0.53, 0.10, 0.44, 0.78], facecolor="#0e1117")
        ax2.imshow(compress((E_xy*ph).real, ref).T, origin="lower", cmap="RdBu_r", vmin=-1, vmax=1,
                   extent=[xy_x[0], xy_x[-1], xy_y[0], xy_y[-1]], interpolation="bilinear")
        for x in (X_REF, X_DE, X_DIR):
            ax2.plot(x, 0, "o", ms=8, color="#e0a060")
        ax2.set_title(f"H-plane cut at z = {Z_CUT:.0f} mm (elements seen end-on)", color="w", fontsize=16)
        ax2.set_xlabel("x (mm) — boom axis, forward →"); ax2.set_ylabel("y (mm)")
        ax2.set_aspect("equal")
        fig.text(0.5, 0.012, "Reflector · driven element (hairpin-matched) · director   |   "
                 "colour: signed |Ez|^0.35, phase-swept over one RF period",
                 ha="center", color="#b0b8c4", fontsize=13)
        fig.savefig(os.path.join(tmp, f"f_{k:03d}.png"), facecolor=fig.get_facecolor())
        if k == 0:
            fig.savefig(os.path.join(OUT_DIR, "yagi915_efield_still.png"), facecolor=fig.get_facecolor())
        plt.close(fig)

    out = os.path.join(OUT_DIR, "yagi915_efield.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", str(CYCLES - 1),
                    "-framerate", str(FPS), "-i", os.path.join(tmp, "f_%03d.png"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out],
                   check=True)
    shutil.rmtree(tmp)
    print("saved", out)


if __name__ == "__main__":
    main()
