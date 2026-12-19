# Theory of operation

This document explains how the antenna works, how it was designed and why each part of the
hardware (hairpin, choke, snap-in feed) exists. It assumes basic RF background (impedance,
S-parameters, Smith chart).

---

## 1. The Yagi-Uda array in one page

A Yagi-Uda is an **end-fire array** with one driven element and several parasitic elements.
The parasitic elements are not connected to the feed line: their currents are *induced* by
the near field of the driven element.

For an array of N thin wires the terminal voltages and currents are related by the mutual
impedance matrix:

```
V_i = Σ_j Z_ij · I_j
```

The parasitic elements are short-circuited at their centre (V = 0), so for a 3-element
Yagi (1 = reflector, 2 = driven, 3 = director):

```
0   = Z11·I1 + Z12·I2 + Z13·I3
V2  = Z21·I1 + Z22·I2 + Z23·I3
0   = Z31·I1 + Z32·I2 + Z33·I3
```

Solving these gives the amplitude and **phase** of the parasitic currents. What sets that
phase is each parasitic element's own reactance (the imaginary part of Z11 or Z33):

* **Reflector**: longer than resonant, so it is **inductive**. Its current lags, and together with
  the 0.2 λ spacing that cancels radiation towards the back and reinforces it towards the front.
* **Director**: shorter than resonant, so it is **capacitive**. Its current leads, which pulls the
  beam forward.

Mutual coupling also lowers the driven element's input resistance well below the 73 Ω
of an isolated half-wave dipole. In this design the driven element sees about **37 Ω** at
resonance. There is a classic trade-off here: the geometries with the highest gain and
F/B couple the parasitics most tightly, and so they show the lowest input resistance.

## 2. Design constraints and optimisation

| Constraint | Value |
|---|---|
| Frequency | 902–928 MHz (ISM, LoRa / Meshtastic), centre 915 MHz, λ = 327.6 mm |
| Element material | RG-213 centre conductor, 7 × 0.75 mm Cu, Ø2.26 mm |
| Boom | Printed in one piece on a Bambu Lab A1 mini (180 × 180 mm bed) |
| Elements | 3 (reflector, driven, one director): ~115 mm of element spacing fits the bed |

The geometry was optimised with **NEC-2** (necpp) using differential evolution over the 3 lengths
and 2 spacings. The cost function rewarded forward gain and F/B, and penalised VSWR > 1.5,
at 902, 915 and 928 MHz, with the total spacing limited to 150 mm. The result:

| Element | Position (mm) | Length (mm) |
|---|---|---|
| Reflector | 0.0 | 161.6 |
| Driven | 66.1 (0.20 λ) | 151.1 direct feed / **146.8 with hairpin** |
| Director | 115.0 (0.15 λ further) | 136.8 |

NEC-2 results with direct feed: Z ≈ 36.9 − j6.1 Ω at 915 MHz, VSWR ≤ 1.49 across the band,
**7.7 dBi**, F/B 21–27 dB. A ±2 mm error on all elements keeps the VSWR below 1.9.

A 4-element version (2 directors) reaches 9.6 dBi, but it needs about 225 mm of spacing, which
means a two-piece boom.

### Why not simply re-optimise for 50 Ω?

Another NEC run forced the geometry to present 50 Ω directly. It reached VSWR 1.02, but gain
fell to 7.1 dBi and F/B to 22 dB. That costs 0.6 dB of gain to recover the 0.12 dB of
mismatch loss that a VSWR of 1.4 causes, so the net result is **0.5 dB worse**. The correct
approach is to keep the high-gain geometry and add a lossless matching network.

## 3. Hairpin (beta) match — an L-network

When the driven element's resistance R is lower than Z0, an L-network brings it to 50 Ω with
two reactive elements:

```
series:  Xs = −√(R·(Z0 − R))          (capacitive)
shunt:   Xp = Z0·√(R / (Z0 − R))      (inductive)
```

* The **series capacitor** costs nothing to add: the driven element is cut **shorter** than
  resonance, so it becomes capacitive. Going from 151.1 to 146.8 mm gives
  Z = 33.2 − j23.6 Ω, exactly −√(33.2·16.8).
* The **shunt inductor** is the hairpin: Xp = 50·√(33.2/16.8) = **70.3 Ω**, i.e.
  **L ≈ 12.2 nH** at 915 MHz.

The hairpin is a short-circuited two-wire line (a stub). For legs of diameter d spaced D apart:

```
Z0_line = 276 · log10(2D/d)          D = 6 mm, d = 1 mm  →  Z0 ≈ 298 Ω
X       = Z0_line · tan(βl)          X = 70.3 Ω          →  l ≈ 12.1 mm
```

At 915 MHz the stub is only 0.037 λ long, so it behaves almost like a lumped inductor.
Two practical consequences follow:

* **Parasitic inductance matters.** A 6 mm shorting bar of Ø1 mm wire alone has about 2.9 nH
  (L ≈ 0.2·l·[ln(4l/d) − 0.75] nH, with l and d in mm). That is about 25 % of the total, and the
  solder joints add more. On top of that, the gap region and the coupling between the U and the feed
  are not an ideal lumped inductor: the full-wave openEMS model of the physical U puts the match at
  ~938 MHz for the nominal length (see `simulation/`). The length has to be found on the bench, which
  is why the boom lets you slide the U.
* **Tuning is nearly orthogonal.** The dipole length mostly moves the imaginary part. The U
  length mostly moves the real part.

Extra benefits of the hairpin:

* **DC path to ground.** Both dipole halves are DC-shorted to the coax braid, which
  bleeds static charge away from the radio front-end.
* **No capacitor.** A gamma match at 915 MHz would need a few pF of series capacitance,
  which drifts with humidity and temperature.
* **It is symmetric.** It adds no imbalance of its own. A gamma match is asymmetric, which makes the
  common-mode problem worse.

The coax runs on the symmetry plane of the antenna. Its braid must **not** be bonded to the
middle of the U: that would short half of the hairpin line and unbalance it.

## 4. Common-mode current and the choke

A coax feeding a balanced dipole is an unbalanced-to-balanced transition. Part of the current
returns on the **outside of the braid**, and the feed line becomes an asymmetric extension of one
dipole half. Symptoms:

* the frequency of the S11 minimum and the impedance change when the cable is touched or moved;
* false minima and shallow matching;
* a distorted pattern and radiation from the cable.

The prototype showed this very clearly (see `tuning_and_measurements.md`). Without a choke the
VNA showed a minimum at 1016 MHz. With turns of coax wound on the boom it moved to
832–870 MHz. With a proper choke it settled at 915 MHz, −27.7 dB.

### Where the choke goes

The braid's outer surface forms a common-mode transmission line of a few hundred ohms. A
high-impedance choke placed a distance *d* away from the feed is **transformed** along that line.
At d ≈ λ/4 it looks like a **short** at the feed point. Rules used here:

* keep the unchoked length (feed terminals → choke) **below λ/10 ≈ 33 mm**. Here it is ~22–25 mm;
* run the coax **perpendicular to the elements**, on the symmetry plane;
* orient a coil choke so that its turns have **no segments parallel to the elements** and its axis
  is **not along the boom**. The dipole's magnetic field circles the dipole, so a coil with its axis
  along the boom couples strongly. Turns wound *around the boom* behave like small parasitic
  elements, and they pulled the resonance down by ~40 MHz per half turn.

### Choke options at 915 MHz

| Option | Comment |
|---|---|
| NiZn ferrite (Fair-Rite 61/67 class) | Works, mostly through loss (µ''). Use 1–2 turns at most: more turns put the SRF below 915 MHz |
| MnZn ferrite (high-µ, often green-coated toroids) | **Does not work.** Its impedance peaks at a few MHz |
| λ/4 sleeve (bazooka) | Very good. A sleeve of RG-213 braid over the RG-174, ≈ 66–74 mm after trimming (VF ≈ 0.8–0.9), open end at the feed |
| Resonant air coil (this repo's printed spool) | 1.75–2.5 turns of RG-174 at Ø10.8 mm and 4 mm pitch. NEC predicts an SRF of 1040 MHz (1.75 turns) and 890 MHz (2 turns) without dielectric. The PVC and PLA pull it down 10–15 % |

The spool bends the RG-174 to a 5.4 mm radius, below the cable's static minimum of about
12–14 mm. On the prototype the measured effect is negligible. Still, fix the coil in place, do not
rewind it repeatedly, and use RG-316 (PTFE) for a long-term installation.

### Measuring a choke

Use a series-thru fixture: two SMA ports on a ground plane, and the coax under test (centre and
braid tied together at both ends) as the series element, at a fixed height. Calibrate SOLT at the
SMA planes, normalise S21 with a plain coax of the same length, then compute:

```
Z_CM = 2·Z0·(1 − S21)/S21        target |Z_CM| ≥ 500 Ω over 902–928 MHz
```

| Z_CM | S21 |
|---|---|
| 100 Ω | −6 dB |
| 500 Ω | −15.6 dB |
| 1000 Ω | −21 dB |

A grounded shield wall between the two ports is essential: 0.2 pF of direct coupling already
equals 870 Ω at 915 MHz.

## 5. Mechanical and material notes

* **PLA loading.** About 20 mm of each element sits inside the boom (εr ≈ 2.7 with partial infill).
  This lowers the resonance by a few MHz. Cut the elements 1.5–2 mm long and trim them.
* **Temperature.** PLA softens at about 55–60 °C, which a window in direct summer sun can reach.
  Print the boom and the mount in **PETG or ASA** for outdoor use.
* **Element wire.** The RG-213 centre conductor is stranded. Stretch it straight and tin it along its
  full length: it becomes stiff and round, and its diameter matches the model.
* **Metal nearby.** With F/B ≈ 28 dB very little power is radiated backwards, so a window grille
  behind the reflector hardly changes the gain. It can still shift S11 if it is close, especially when
  the bars are parallel to the elements. The mount puts the reflector ≈ 135 mm (0.4 λ) from the
  grille. Re-measure S11 once the antenna is installed.
