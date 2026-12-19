# 915 MHz 3-Element Yagi with a 3D-Printed Boom

![The antenna](images/antenna_photo.jpg)

A compact, high-performance Yagi-Uda for the **902–928 MHz ISM band** (LoRa, Meshtastic,
LoRaWAN US915). It is built from parts anyone can get:

* **Elements** made from the centre conductor of RG-213 coax (Ø2.26 mm, stiff and solderable).
* **A one-piece printed boom** that fits a 180 × 180 mm bed (Bambu Lab A1 mini).
* A **hairpin (beta) match** to 50 Ω: lossless, adjustable, and it DC-grounds the dipole for ESD protection.
* A **snap-in driven element**: you solder the feed outside the boom, so no PLA melts.
* A printed spool for a **resonant common-mode choke** made from the feed coax itself.
* An optional **window-bar mount** that adds no metal near the antenna.

| 3D model of the assembly |
|---|
| ![Assembly](images/boom_assembly.png) |

| | |
|---|---|
| Frequency | 902–928 MHz (centre 915 MHz) |
| Gain | 7.7 dBi (5.6 dBd), NEC-2 and openEMS agree |
| Front-to-back | ≈ 27 dB at 915 MHz (NEC-2 27.5 dB, openEMS 27.7 dB) |
| Beamwidth | ≈ 66° E-plane / ≈ 107° H-plane (−3 dB, NEC-2) |
| Impedance | 50 Ω via hairpin; VSWR ≤ 1.37 across the band (NEC-2) |
| **Measured** (prototype) | **S11 = −27.7 dB at 915 MHz, Z = 49 + j3.5 Ω (VSWR 1.08)** during the tuning session; SYSJOINT SV4401A sweeps: minimum −19.7 to −28.9 dB between 920 and 931 MHz, whole ISM band better than about −12 dB. Results vary between measurements; see [measurements](docs/tuning_and_measurements.md) |
| Polarisation | Linear, set by element orientation (vertical with the boom horizontal) |
| Boom | 167 × 12 × 22 mm, ~41 cm³ of filament |

## Repository layout

```
hardware/
  boom/    yagi915_boom.scad / .stl          printed boom v3.1 (snap-in feed)
  choke/   rg174_choke_spool.scad / .stl     resonant choke spool for RG-174
  mount/   window_bar_mount_arm.scad / .stl  extension arm for window bars
  renders/ assembly_views.scad + make_assembly_animation.sh   exploded view / assembly animation
docs/
  theory.md                    how it works: Yagi, hairpin L-network, common mode, chokes
  build_guide.md               printing, BOM, step-by-step assembly
  tuning_and_measurements.md   VNA tuning procedure and prototype measurement log
  drawings/                    A3 dimensioned assembly drawing (PDF/PNG) + generator script
  measurements/                raw .s1p VNA data + plotting/comparison scripts
simulation/
  nec/       yagi915_nec.py        NEC-2 model (seconds), plots and CSV
  openems/   yagi915_openems.py    openEMS FDTD model (minutes), S11, Smith, NF2FF pattern
  compare_nec_openems.py           NEC vs openEMS vs measurement overlay
images/                            renders and result plots
```

## Quick start

1. **Print** `hardware/boom/yagi915_boom.stl` (no supports, 4 walls, 25 % infill; PETG/ASA
   outdoors) and `hardware/choke/rg174_choke_spool.stl`.
2. **Cut** the elements from tinned RG-213 centre conductor: reflector 161.6 mm, director
   136.8 mm, driven element 2 × 70.4 mm with a 6 mm gap.
3. **Solder outside the boom**: dipole halves + RG-174 (centre up, braid down) + a Ø1 mm copper
   U with legs 6 mm apart. Snap the assembly into the boom from the +Y side, U first.
4. **Wind the choke** (1.75 turns of RG-174 on the spool) and tie it 48 mm from the reflector.
5. **Tune** with a VNA by sliding the U's shorting bar until S11 crosses 50 Ω (12.1 mm from the
   dipole axis is the ideal-inductor starting point; the final length depends on your build). Then fix
   the feed with epoxy.

Full instructions: [docs/build_guide.md](docs/build_guide.md) ·
Dimensions: [docs/drawings/assembly_drawing_v3.1.pdf](docs/drawings/assembly_drawing_v3.1.pdf)

| Feed, +Y side (coax) | Feed, −Y side (hairpin) | Choke spool |
|---|---|---|
| ![](images/feed_plus_y.png) | ![](images/feed_minus_y.png) | ![](images/choke_spool.png) |

## How it works (short version)

* **Yagi-Uda.** The reflector (inductive, longer) and the director (capacitive, shorter) are excited
  by mutual coupling. Their currents add forward and cancel backward. The geometry was optimised in
  NEC-2 for gain, F/B and bandwidth within the printer's bed size.
* **Hairpin match.** Coupling lowers the driven element's resistance to ~33–37 Ω. Shortening the dipole
  to 146.8 mm makes it capacitive (33.2 − j23.6 Ω). A shorted two-wire stub (the U, ≈ 12 nH) across the
  feed completes an L-network to 50 Ω. Re-optimising the geometry for a direct 50 Ω feed would cost
  0.6 dB of gain to save 0.12 dB of mismatch loss.
* **Common-mode choke.** It is mandatory. Without it the coax braid becomes part of the antenna: the
  prototype's S11 minimum moved between 832 and 1016 MHz depending on what the cable did. Keep the choke
  within λ/10 (33 mm) of the feed, and orient it so that it does not couple to the elements.

Details, equations and design decisions: [docs/theory.md](docs/theory.md)

## Measured results

S11 of the assembled prototype, three sweeps with a SYSJOINT SV4401A VNA. Each measurement gives
slightly different values, but they always fall in the same region: a minimum between ~920 and
~931 MHz, and the whole ISM band better than about −12 dB.
Conditions and raw data: [docs/tuning_and_measurements.md](docs/tuning_and_measurements.md).

**Latest sweep (2026-12-19, recorded while filming)**: minimum **−28.9 dB at 930.7 MHz
(50.1 + j3.6 Ω, VSWR 1.07)**; −13.4 dB at 902 MHz, −15.1 dB at 915 MHz, −24.7 dB at 928 MHz;
−10 dB bandwidth 882–945 MHz ([raw .s1p](docs/measurements/yagi915_sv4401a_20261219.s1p)).

| SV4401A screen, 2026-12-19 | Plotted from the .s1p |
|---|---|
| ![SV4401A S11, 2026-12-19](images/vna_s11_20261219.jpg) | ![SV4401A sweep 2026-12-19](images/sv4401a_sweep_20261219.png) |

The large circles on the Smith chart are not the antenna: they are its out-of-band reflection
rotated by ~1.1 m of uncompensated cable (round-trip delay ≈ 11.2 ns, EDELAY = 0). |S11| is not
affected by that, but the impedance values of sweeps taken on different reference planes are
not directly comparable; see
[Reference plane](docs/tuning_and_measurements.md#reference-plane-why-the-smith-chart-shows-large-circles).

![Comparison with the DP000011 sweep](images/compare_reference_plane.png)

Earlier sweeps:

| SV4401A, first attempt (not optimised) | SV4401A, DP000011 ([raw .s1p](docs/measurements/yagi915_sv4401a_DP000011.s1p)) |
|---|---|
| ![SV4401A S11, first attempt](images/vna_s11_assembled_first_attempt.jpg) | ![SV4401A S11, DP000011](images/sv4401a_sweep_DP000011.png) |

## Simulation

![NEC vs openEMS vs measurement](images/nec_vs_openems.png)

NEC-2 and a full-wave openEMS FDTD model agree on the array: 7.7 dBi, 27–28 dB F/B, and the
direct-fed impedance. They differ on the hairpin. NEC uses an ideal inductor; openEMS models the
physical U and moves the match to ~938 MHz for the nominal 12.1 mm length. That is why the U is
adjustable. See [simulation/README.md](simulation/README.md).

![openEMS pattern](images/pattern_openems.png)

## E-field animation (openEMS)

![Simulated E-field at 915 MHz](images/video/yagi915_efield.gif)

Instantaneous Ez field at 915 MHz from the openEMS FDTD model. Left: the E-plane, which contains
the elements. Right: an H-plane cut 30 mm above the feed. The phase is swept over one RF period:
the reflector and the director push the radiated energy forwards (+x). Full-resolution video:
[images/video/yagi915_efield.mp4](images/video/yagi915_efield.mp4). Generated with
`simulation/openems/yagi915_field_dump.py` + `make_field_animation.py`.

Assembly animations (exploded view, snap-in feed close-up) are in [images/video/](images/video/),
rendered with `hardware/renders/make_assembly_animation.sh`.

![Exploded view](images/exploded_view.png)

## Requirements

* OpenSCAD 2021+ to modify the parts (the STLs are ready to print)
* Python 3 with `numpy matplotlib necpp` for NEC; openEMS + CSXCAD Python bindings for FDTD
* A VNA for tuning

## Credits and license

Designed, built and measured by **Sebastián Caccavallo — ELECTGPL** (YouTube).
Released under the MIT License (see [LICENSE](LICENSE)).
