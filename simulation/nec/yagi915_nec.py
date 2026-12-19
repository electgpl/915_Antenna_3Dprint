#!/usr/bin/env python3
"""
3-element 915 MHz Yagi-Uda — NEC-2 model (necpp).

Free-space, copper wires (RG-213 centre conductor, Ø2.26 mm).
The driven element is shortened to 146.8 mm and matched to 50 Ω with a
hairpin (shunt inductance across the feed gap), i.e. an L-network:
series C (short dipole) + shunt L (hairpin).

Outputs (in ./results):
  nec_s11_vswr.png   |S11| and VSWR vs frequency (hairpin and direct feed)
  nec_smith.png      Feed impedance on the Smith chart
  nec_pattern.png    E-plane and H-plane gain patterns at 915 MHz
  nec_sweep.csv      f, Z_ant, Z_in (hairpin), S11, VSWR, gain, F/B

Requirements:  pip install necpp numpy matplotlib
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import necpp

# ------------------------- CONFIGURATION -------------------------
F_START, F_STOP, F_STEP = 850.0, 980.0, 2.0   # MHz
F0 = 915.0                                     # MHz, pattern frequency
Z0 = 50.0

WIRE_RADIUS = 1.13e-3          # m (RG-213 centre conductor Ø2.26 mm)
SEGMENTS = 21                  # per element (odd → centre feed segment)

# element positions along the boom (m) and lengths (m)
X_POS = [0.0, 66.1e-3, 115.0e-3]            # reflector, driven, director
L_REF, L_DE_DIRECT, L_DE_HAIRPIN, L_DIR = 161.6e-3, 151.1e-3, 146.8e-3, 136.8e-3
L_HAIRPIN_NH = 12.2            # shunt inductance of the hairpin (nH)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
# ------------------------------------------------------------------


def build(lengths):
    n = necpp.nec_create()
    for i, (L, x) in enumerate(zip(lengths, X_POS)):
        necpp.nec_wire(n, i + 1, SEGMENTS, x, -L/2, 0, x, L/2, 0, WIRE_RADIUS, 1, 1)
    necpp.nec_geometry_complete(n, 0)
    necpp.nec_gn_card(n, -1, 0, 0, 0, 0, 0, 0, 0)           # free space
    necpp.nec_ld_card(n, 5, 0, 0, 0, 5.8e7, 0, 0)           # copper conductivity
    return n


def sweep(lengths, freqs):
    """Returns Z_ant, forward gain (dBi) and F/B (dB) for each frequency."""
    n = build(lengths)
    nf = len(freqs)
    necpp.nec_fr_card(n, 0, nf, freqs[0], freqs[1] - freqs[0])
    necpp.nec_ex_card(n, 0, 2, SEGMENTS//2 + 1, 0, 1.0, 0, 0, 0, 0, 0)
    # theta = 90° (horizon), phi = 0° (forward, +X) and 180° (back)
    necpp.nec_rp_card(n, 0, 1, 2, 0, 5, 0, 0, 90, 0, 0, 180, 0, 0)
    z = np.array([complex(necpp.nec_impedance_real(n, k), necpp.nec_impedance_imag(n, k))
                  for k in range(nf)])
    gf = np.array([necpp.nec_gain(n, k, 0, 0) for k in range(nf)])
    gb = np.array([necpp.nec_gain(n, k, 0, 1) for k in range(nf)])
    necpp.nec_delete(n)
    return z, gf, gf - gb


def pattern(lengths, f):
    """E-plane (contains the elements) and H-plane (perpendicular) cuts."""
    n = build(lengths)
    necpp.nec_fr_card(n, 0, 2, f, 1.0)            # 2 points (necpp needs > 1)
    necpp.nec_ex_card(n, 0, 2, SEGMENTS//2 + 1, 0, 1.0, 0, 0, 0, 0, 0)
    # E-plane = XY plane (elements along Y, boom along X): theta = 90°, phi 0..360
    necpp.nec_rp_card(n, 0, 1, 361, 0, 5, 0, 0, 90, 0, 0, 1, 0, 0)
    e = np.array([necpp.nec_gain(n, 0, 0, p) for p in range(361)])
    necpp.nec_delete(n)
    n = build(lengths)
    necpp.nec_fr_card(n, 0, 2, f, 1.0)
    necpp.nec_ex_card(n, 0, 2, SEGMENTS//2 + 1, 0, 1.0, 0, 0, 0, 0, 0)
    # H-plane = XZ plane: phi = 0°, theta 0..360 (forward +X is theta = 90°)
    necpp.nec_rp_card(n, 0, 361, 1, 0, 5, 0, 0, 0, 0, 1, 0, 0, 0)
    h = np.array([necpp.nec_gain(n, 0, t, 0) for t in range(361)])
    necpp.nec_delete(n)
    return e, h


def s11(z):
    return (z - Z0)/(z + Z0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    f = np.arange(F_START, F_STOP + F_STEP/2, F_STEP)
    w = 2*np.pi*f*1e6

    # hairpin version
    z_hp, g_hp, fb_hp = sweep([L_REF, L_DE_HAIRPIN, L_DIR], f)
    zl = 1j*w*L_HAIRPIN_NH*1e-9
    zin_hp = z_hp*zl/(z_hp + zl)
    # direct-feed version
    z_dir, g_dir, fb_dir = sweep([L_REF, L_DE_DIRECT, L_DIR], f)

    G_hp, G_dir = s11(zin_hp), s11(z_dir)
    vswr = lambda G: (1 + abs(G))/(1 - abs(G))

    with open(os.path.join(OUT_DIR, "nec_sweep.csv"), "w") as fh:
        fh.write("f_MHz,Zant_re,Zant_im,Zin_re,Zin_im,S11_dB,VSWR,Gain_dBi,FB_dB\n")
        for k in range(len(f)):
            fh.write(f"{f[k]:.1f},{z_hp[k].real:.2f},{z_hp[k].imag:.2f},{zin_hp[k].real:.2f},"
                     f"{zin_hp[k].imag:.2f},{20*np.log10(abs(G_hp[k])):.2f},{vswr(G_hp[k]):.3f},"
                     f"{g_hp[k]:.2f},{fb_hp[k]:.2f}\n")

    # summary
    for fx in (902, 915, 928):
        k = np.argmin(abs(f - fx))
        print(f"{fx} MHz  Zin = {zin_hp[k].real:5.1f}{zin_hp[k].imag:+5.1f}j  "
              f"VSWR = {vswr(G_hp[k]):.2f}  G = {g_hp[k]:.2f} dBi  F/B = {fb_hp[k]:.1f} dB")

    # |S11| / VSWR
    fig, ax = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    ax[0].plot(f, 20*np.log10(abs(G_hp)), label="Hairpin L-network (DE 146.8 mm)")
    ax[0].plot(f, 20*np.log10(abs(G_dir)), "--", label="Direct feed (DE 151.1 mm)")
    ax[0].axvspan(902, 928, color="0.9", zorder=0)
    ax[0].set_ylabel("|S11| (dB)"); ax[0].grid(True, alpha=0.4); ax[0].legend()
    ax[0].set_title("NEC-2: 3-element Yagi, 915 MHz")
    ax[1].plot(f, g_hp, label="Gain (dBi)")
    ax[1].plot(f, fb_hp, label="F/B (dB)")
    ax[1].axvspan(902, 928, color="0.9", zorder=0)
    ax[1].set_xlabel("Frequency (MHz)"); ax[1].set_ylabel("dB"); ax[1].grid(True, alpha=0.4)
    ax[1].legend()
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "nec_s11_vswr.png"), dpi=150)

    # Smith chart
    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    t = np.linspace(0, 2*np.pi, 400)
    ax.plot(np.cos(t), np.sin(t), "k", lw=0.8)
    for r in (0.2, 0.5, 1, 2, 5):
        c, rad = r/(1 + r), 1/(1 + r)
        ax.plot(c + rad*np.cos(t), rad*np.sin(t), color="0.75", lw=0.5)
    for x in (0.2, 0.5, 1, 2, 5):
        for s in (1, -1):
            zz = 1j*s*x + np.logspace(-3, 3, 400)
            g = (zz - 1)/(zz + 1); ax.plot(g.real, g.imag, color="0.75", lw=0.5)
    ax.axhline(0, color="0.75", lw=0.5)
    ax.plot(G_hp.real, G_hp.imag, label="Hairpin L-network")
    ax.plot(G_dir.real, G_dir.imag, "--", label="Direct feed")
    k = np.argmin(abs(f - F0))
    ax.plot(G_hp[k].real, G_hp[k].imag, "o", color="C0"); ax.plot(G_dir[k].real, G_dir[k].imag, "o", color="C1")
    ax.set_aspect("equal"); ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.axis("off")
    ax.legend(loc="lower right", fontsize=8); ax.set_title(f"S11, {F_START:.0f}–{F_STOP:.0f} MHz (dot = {F0:.0f} MHz)")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "nec_smith.png"), dpi=150)

    # patterns
    e, h = pattern([L_REF, L_DE_HAIRPIN, L_DIR], F0)
    fig = plt.figure(figsize=(10, 5))
    for i, (data, name) in enumerate(((e, "E-plane (contains the elements)"),
                                      (h, "H-plane (perpendicular to elements)"))):
        a = fig.add_subplot(1, 2, i + 1, projection="polar")
        # forward direction (+X, boom tip) drawn at 0°
        ang = np.radians(np.arange(361)) if i == 0 else np.radians(90 - np.arange(361))
        a.plot(ang, np.clip(data, -30, None))
        a.set_rlim(-30, 10); a.set_theta_zero_location("E"); a.set_title(name, fontsize=10)
    fig.suptitle(f"NEC-2 gain pattern at {F0:.0f} MHz (dBi), boom along 0°")
    fig.tight_layout(); fig.savefig(os.path.join(OUT_DIR, "nec_pattern.png"), dpi=150)
    print("Results written to", OUT_DIR)


if __name__ == "__main__":
    main()
