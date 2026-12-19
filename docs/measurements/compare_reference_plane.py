#!/usr/bin/env python3
"""Compare two measured .s1p sweeps that were taken on different reference planes.

The round-trip delay of each sweep is estimated from the out-of-band phase slope of S11
(where the antenna reflects strongly and the phase rotation is dominated by the cable).
The second sweep is then shifted by the delay difference (lossless-line approximation)
so that both impedance traces refer to the same plane. |S11| is not affected by a
lossless shift, so magnitude differences between sweeps are real.

Edit the configuration block and run (no command-line arguments needed).
Requirements: pip install numpy matplotlib
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------- CONFIGURATION -------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
S1P_REF = os.path.join(HERE, "yagi915_sv4401a_DP000011.s1p")   # reference sweep
S1P_NEW = os.path.join(HERE, "yagi915_sv4401a_20261219.s1p")   # sweep to be shifted
LABEL_REF = "DP000011"
LABEL_NEW = "2026-12-19"
DELAY_WINDOWS_HZ = ((850e6, 880e6), (950e6, 1000e6))  # out-of-band windows for the phase fit
PLOT_RANGE_HZ = (850e6, 1000e6)
SMITH_RANGE_HZ = (880e6, 960e6)
BAND_HZ = (902e6, 928e6)
OUT_PNG = os.path.join(HERE, "compare_reference_plane.png")
# ------------------------------------------------------------------


def read_s1p_ri(path):
    """Minimal Touchstone reader (RI or MA format, Hz/kHz/MHz/GHz)."""
    fmt, unit, rows = "MA", 1e9, []
    scale = {"HZ": 1, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}
    with open(path) as fh:
        for line in fh:
            line = line.split("!")[0].strip()
            if not line:
                continue
            if line.startswith("#"):
                for t in line[1:].upper().split():
                    unit = scale.get(t, unit)
                    fmt = t if t in ("RI", "MA", "DB") else fmt
                continue
            rows.append([float(v) for v in line.split()[:3]])
    d = np.array(rows)
    f = d[:, 0] * unit
    if fmt == "RI":
        g = d[:, 1] + 1j * d[:, 2]
    elif fmt == "MA":
        g = d[:, 1] * np.exp(1j * np.radians(d[:, 2]))
    else:
        g = 10 ** (d[:, 1] / 20) * np.exp(1j * np.radians(d[:, 2]))
    return f, g


def round_trip_delay(f, g):
    taus = []
    for lo, hi in DELAY_WINDOWS_HZ:
        s = (f >= lo) & (f <= hi)
        if s.sum() > 5:
            p = np.polyfit(f[s], np.unwrap(np.angle(g[s])), 1)
            taus.append(-p[0] / (2 * np.pi))
    return float(np.mean(taus))


def summary(name, f, g):
    z = 50 * (1 + g) / (1 - g)
    db = 20 * np.log10(np.abs(g))
    sel = (f >= PLOT_RANGE_HZ[0]) & (f <= PLOT_RANGE_HZ[1])
    i = np.argmin(np.where(sel, db, 99))
    print(f"{name}: minimum {f[i]/1e6:.1f} MHz, {db[i]:.1f} dB, Z = {z[i]:.1f} ohm")
    for fm in (902e6, 915e6, 928e6):
        k = np.argmin(np.abs(f - fm))
        print(f"   {fm/1e6:.0f} MHz: {db[k]:.1f} dB, Z = {z[k]:.1f} ohm")


def smith_grid(ax):
    t = np.linspace(0, 2 * np.pi, 400)
    for r in (0, 0.2, 0.5, 1, 2, 5):
        c, rad = r / (1 + r), 1 / (1 + r)
        ax.plot(c + rad * np.cos(t), rad * np.sin(t), color="0.85", lw=0.6)
    for x in (0.2, 0.5, 1, 2, 5):
        for sg in (1, -1):
            z = 1j * sg * x + np.linspace(0, 50, 3000)
            gg = (z - 1) / (z + 1)
            ax.plot(gg.real, gg.imag, color="0.85", lw=0.6)
    ax.plot(np.cos(t), np.sin(t), "k", lw=1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05)


def main():
    fr, gr = read_s1p_ri(S1P_REF)
    fn, gn = read_s1p_ri(S1P_NEW)
    tr, tn = round_trip_delay(fr, gr), round_trip_delay(fn, gn)
    dt = tn - tr
    print(f"round-trip delay: {LABEL_REF} {tr*1e9:.2f} ns, {LABEL_NEW} {tn*1e9:.2f} ns, "
          f"difference {dt*1e9:.2f} ns")
    gs = gn * np.exp(1j * 2 * np.pi * fn * dt)
    summary(LABEL_REF, fr, gr)
    summary(LABEL_NEW + " (as measured)", fn, gn)
    summary(LABEL_NEW + " (shifted to reference plane)", fn, gs)

    fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))
    a = ax[0]
    a.plot(fr / 1e6, 20 * np.log10(np.abs(gr)), "C0", label=LABEL_REF)
    a.plot(fn / 1e6, 20 * np.log10(np.abs(gn)), "C1", label=LABEL_NEW)
    a.axvspan(BAND_HZ[0] / 1e6, BAND_HZ[1] / 1e6, color="0.9", label="ISM 902–928 MHz")
    a.axhline(-10, color="0.6", ls=":")
    a.set_xlim(PLOT_RANGE_HZ[0] / 1e6, PLOT_RANGE_HZ[1] / 1e6); a.set_ylim(-32, 0)
    a.grid(True); a.legend(fontsize=8)
    a.set_xlabel("Frequency (MHz)"); a.set_ylabel("|S11| (dB)")
    a.set_title("|S11| (unaffected by a lossless reference-plane shift)")

    a = ax[1]
    smith_grid(a)
    traces = ((fr, gr, LABEL_REF, "C0"),
              (fn, gn, LABEL_NEW + " as measured", "C1"),
              (fn, gs, f"{LABEL_NEW} shifted by {-dt*1e9:.2f} ns", "C2"))
    for f, g, lab, c in traces:
        s = (f >= SMITH_RANGE_HZ[0]) & (f <= SMITH_RANGE_HZ[1])
        a.plot(g[s].real, g[s].imag, c, lw=1.1, label=lab)
        b = (f >= BAND_HZ[0]) & (f <= BAND_HZ[1])
        a.plot(g[b].real, g[b].imag, c, lw=3.5)
    a.legend(fontsize=7, loc="lower left")
    a.set_title(f"S11 {SMITH_RANGE_HZ[0]/1e6:.0f}–{SMITH_RANGE_HZ[1]/1e6:.0f} MHz "
                "(thick = 902–928 MHz)")
    plt.tight_layout()
    plt.savefig(OUT_PNG, dpi=130)
    print("saved", OUT_PNG)


if __name__ == "__main__":
    main()
