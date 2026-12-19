#!/usr/bin/env python3
"""Plot |S11| and the Smith chart of a measured Touchstone .s1p file.

Edit S1P_FILE below and run (no command-line arguments needed).
Requirements: pip install numpy matplotlib
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------- CONFIGURATION -------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
S1P_FILE = os.path.join(HERE, "yagi915_sv4401a_DP000011.s1p")
OUT_PNG = os.path.join(HERE, "yagi915_sv4401a_DP000011.png")
TITLE = "Measured S11 — SYSJOINT SV4401A (DP000011.s1p)"
MARKERS_MHZ = (902, 915, 928)
# ------------------------------------------------------------------


def read_s1p(path):
    fmt, unit, z0, rows = "MA", 1e9, 50.0, []
    scale = {"HZ": 1, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}
    with open(path) as fh:
        for line in fh:
            line = line.split("!")[0].strip()
            if not line:
                continue
            if line.startswith("#"):
                tok = line[1:].upper().split()
                for t in tok:
                    if t in scale:
                        unit = scale[t]
                    if t in ("RI", "MA", "DB"):
                        fmt = t
                if "R" in tok:
                    z0 = float(tok[tok.index("R") + 1])
                continue
            rows.append([float(v) for v in line.split()[:3]])
    d = np.array(rows)
    f = d[:, 0]*unit
    if fmt == "RI":
        g = d[:, 1] + 1j*d[:, 2]
    elif fmt == "MA":
        g = d[:, 1]*np.exp(1j*np.radians(d[:, 2]))
    else:
        g = 10**(d[:, 1]/20)*np.exp(1j*np.radians(d[:, 2]))
    return f, g, z0


def main():
    f, g, z0 = read_s1p(S1P_FILE)
    db = 20*np.log10(abs(g))
    z = z0*(1 + g)/(1 - g)
    k = np.argmin(np.convolve(db, np.ones(7)/7, "same")[5:-5]) + 5
    print(f"Minimum (7-point smoothed): {f[k]/1e6:.1f} MHz, {db[k]:.1f} dB, Z = {z[k]:.1f} Ω")
    for m in MARKERS_MHZ:
        i = np.argmin(abs(f - m*1e6))
        print(f"{m} MHz: {db[i]:.1f} dB, Z = {z[i].real:.1f}{z[i].imag:+.1f}j Ω")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.6))
    a1.plot(f/1e6, db, lw=1)
    a1.axvspan(902, 928, color="0.93", zorder=0)
    a1.set_xlabel("Frequency (MHz)"); a1.set_ylabel("|S11| (dB)"); a1.grid(alpha=0.4)
    a1.set_title(TITLE)
    t = np.linspace(0, 2*np.pi, 400)
    a2.plot(np.cos(t), np.sin(t), "k", lw=0.8)
    for r in (0.2, 0.5, 1, 2, 5):
        c, rad = r/(1 + r), 1/(1 + r)
        a2.plot(c + rad*np.cos(t), rad*np.sin(t), color="0.8", lw=0.5)
    for x in (0.2, 0.5, 1, 2, 5):
        for s in (1, -1):
            zz = 1j*s*x + np.logspace(-3, 3, 400)
            gg = (zz - 1)/(zz + 1); a2.plot(gg.real, gg.imag, color="0.8", lw=0.5)
    a2.axhline(0, color="0.8", lw=0.5)
    a2.plot(g.real, g.imag, lw=1)
    for m in MARKERS_MHZ:
        i = np.argmin(abs(f - m*1e6))
        a2.plot(g[i].real, g[i].imag, "o", color="C1"); a2.annotate(f"{m}", (g[i].real, g[i].imag), fontsize=8)
    a2.set_aspect("equal"); a2.axis("off"); a2.set_xlim(-1.05, 1.05); a2.set_ylim(-1.05, 1.05)
    a2.set_title(f"Smith chart {f[0]/1e6:.0f}–{f[-1]/1e6:.0f} MHz")
    fig.tight_layout(); fig.savefig(OUT_PNG, dpi=150)
    print("saved", OUT_PNG)


if __name__ == "__main__":
    main()
