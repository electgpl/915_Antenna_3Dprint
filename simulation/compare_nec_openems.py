#!/usr/bin/env python3
"""Overlay NEC-2 and openEMS |S11| for the direct-fed and hairpin-fed Yagi.

Needs: simulation/openems/results/oems_sweep_direct.csv and oems_sweep_hp12.1.csv
(run yagi915_openems.py with USE_HAIRPIN=0 and with the default settings first)
and necpp for the NEC part.  Output: simulation/nec_vs_openems.png
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "nec"))
import yagi915_nec as nec  # noqa: E402

OEMS = os.path.join(HERE, "openems", "results")
MEASURED = (915.0, -27.7)      # prototype with hairpin + choke (MHz, dB)

f = np.arange(850.0, 981.0, 2.0)
w = 2*np.pi*f*1e6
z_hp, _, _ = nec.sweep([nec.L_REF, nec.L_DE_HAIRPIN, nec.L_DIR], f)
zl = 1j*w*nec.L_HAIRPIN_NH*1e-9
zin_hp = z_hp*zl/(z_hp + zl)
z_dir, _, _ = nec.sweep([nec.L_REF, nec.L_DE_DIRECT, nec.L_DIR], f)
db = lambda z: 20*np.log10(abs((z - 50)/(z + 50)))

fig, ax = plt.subplots(figsize=(8.5, 4.8))
ax.plot(f, db(z_dir), color="C0", ls="--", label="NEC-2, direct feed (DE 151.1)")
ax.plot(f, db(zin_hp), color="C0", label="NEC-2, hairpin (ideal 12.2 nH)")
for tag, col, ls, lab in (("direct", "C1", "--", "openEMS, direct feed (DE 151.1)"),
                          ("hp12.1", "C1", "-", "openEMS, hairpin (physical U, 12.1 mm)")):
    p = os.path.join(OEMS, f"oems_sweep_{tag}.csv")
    if os.path.exists(p):
        d = np.genfromtxt(p, delimiter=",", names=True)
        ax.plot(d["f_MHz"], d["S11_dB"], color=col, ls=ls, label=lab)
ax.plot(*MEASURED, "k*", ms=11, label="Measured prototype (tuned U + choke)")
ax.axvspan(902, 928, color="0.92", zorder=0)
ax.set_xlabel("Frequency (MHz)"); ax.set_ylabel("|S11| (dB)")
ax.set_ylim(-40, 0); ax.grid(True, alpha=0.4); ax.legend(fontsize=8, loc="lower left")
ax.set_title("915 MHz 3-element Yagi — NEC-2 vs openEMS vs measurement")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "nec_vs_openems.png"), dpi=150)
print("saved nec_vs_openems.png")
