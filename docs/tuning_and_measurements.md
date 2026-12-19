# Tuning and measurements

## Before you start

* **Calibrate the VNA** (SOL) at the end of the cable you will use, or apply port extension
  (cable length × VF, 0.66 for RG-174). Otherwise the impedance you read is rotated by the cable
  on the Smith chart. |S11| and the frequency of the minimum are not affected much; R and X are.
* **Install the choke first.** Without it the S11 you see belongs to "antenna + cable" and is
  useless for tuning (see the log below).
* Measure with the antenna away from the bench and from metal (≥ λ ≈ 33 cm), pointing into
  free space.

## Procedure

1. Check the dimensions with calipers: reflector 161.6, director 136.8, DE halves 70.4 each,
   gap 6.0 mm.
2. **Touch test.** Touch, move and loop the coax behind the choke. The S11 trace must not move
   beyond connector repeatability. If it moves, common-mode current is getting past the choke:
   fix that before going on.
3. Find the S11 minimum and look at the impedance at 915 MHz:
   * **Re(Z) wrong**: change the hairpin length (slide the shorting bar). A longer U means more
     shunt inductance and moves the inductive reactance towards zero. 12.1 mm from the dipole axis
     is the ideal-line starting value. The real optimum depends on the bar, the joints and the
     feed geometry, and the two models in `simulation/` do not agree on it. Start with the legs
     long and find it on the VNA.
   * **Im(Z) wrong**: change the dipole length. Shorter means more capacitive.
   * It converges in 2–3 iterations because the two adjustments are almost orthogonal.
4. Trim the reflector or director only if the minimum is still off-band after step 3.
5. Solder the final bar, cut the excess U and fix the feed with epoxy.

Targets (NEC-2): VSWR 1.27 / 1.01 / 1.37 at 902 / 915 / 928 MHz, i.e. return loss of 16–18 dB at
the band edges.

Do not try to cancel the last few ohms of reactance with a capacitor. ±3 Ω is within the
measurement uncertainty and costs only ~0.006 dB. If you want it, adjust the U by about
1 mm (≈ 1 nH per mm).

## Prototype log

All measurements in this log were taken with a VNA at the end of an RG-174 pigtail,
with the hairpin feed.

| Configuration | S11 minimum | Z at the minimum | Interpretation |
|---|---|---|---|
| No choke | 1016 MHz, −11.2 dB | 82 − j18 Ω | Cable radiating; the minimum belongs to "dipole + braid" |
| 3 turns of RG-174 wound **around the boom** between DE and reflector | 832 MHz, −33 dB | 48 − j1.2 Ω | Good match at the wrong frequency: the turns couple to the antenna |
| 2.5 turns around the boom, same place | 870 MHz, −21 dB | 49.4 − j8.7 Ω | Half a turn moves the minimum 40 MHz, so the coil is a parasitic element |
| 3 turns **behind the reflector** | barely improves | — | Unchoked length ≈ 0.28 λ, so the choke is transformed into a low impedance |
| **Printed spool choke** (axis parallel to the elements, slot at x = 48 mm, +Y face) | **915 MHz, −27.7 dB** | **49 + j3.5 Ω** | VSWR ≈ 1.08, matching the NEC prediction |

Lessons:

1. A wrong choke can give a beautiful S11 at the wrong frequency. Always run the touch test.
2. Keep the choke within λ/10 of the feed, and keep its turns from coupling to the elements.
3. The NEC-2 dimensions worked without trimming any element: only the hairpin was adjusted.

## Full-band sweep of the assembled antenna (first attempt)

> **Note:** this sweep was **not** taken under optimal conditions. It is the result of the
> first attempt with the assembled antenna, recorded as-is. The match could have been improved
> with further tuning: hairpin length, calibration plane and measurement setup.

Setup: SYSJOINT SV4401A VNA, 850 MHz–1 GHz, 500 points, IFBW 6.25 kHz, −12 dBm, OSLT calibration,
electrical delay 0 ps. The calibration plane was not verified at the end of the pigtail.

![S11 of the assembled antenna, first attempt](../images/vna_s11_assembled_first_attempt.jpg)

| Quantity | Value |
|---|---|
| S11 minimum | **926.05 MHz, −18.98 dB**, Z = 45.0 + j9.48 Ω (VSWR ≈ 1.25) |
| S11 at 902 MHz | ≈ −16.5 dB (read from the trace) |
| S11 at 928 MHz | ≈ −17.5 dB (read from the trace) |
| −10 dB bandwidth | ≈ 872–940 MHz (read from the trace) |
| Worst-case mismatch loss in 902–928 MHz | ≈ 0.1 dB |

Even untuned, the whole ISM band stays at VSWR ≤ ~1.35. That agrees with the NEC-2 band-edge
prediction (VSWR 1.27 / 1.37 at 902 / 928 MHz). Compared with the tuning session above
(915 MHz, −27.7 dB), the minimum is ~11 MHz higher and shallower.

How to read the Smith chart: the trace forms a small loop, which is the signature of two coupled
resonances (the dipole + L-network and the hairpin). That loop is what gives the broadband match.
Here it sits slightly above the centre, on the inductive side (X ≈ +0.2 normalised). Bringing it
down to the centre would deepen the minimum. Possible improvements, in this order:

1. Calibrate at the end of the pigtail, or set the electrical delay for the cable (length × VF 0.66).
   With the reference plane at the VNA port the loop is rotated, so the sign of X at the
   terminals cannot be trusted, and the cable loss makes S11 look better than it is.
2. Repeat the touch-the-cable test, and measure with and without the choke spool, to rule out
   common-mode current or a contribution from the choke's own self-resonance.
3. If the feed is still inductive at 915 MHz on the correct reference plane, lengthen the U in
   1 mm steps. About +1.7 nH (≈ 1.5–2 mm) lowers X by ≈ 5 Ω in the L-network model, so
   ≈ 3 mm should cancel the +9.5 Ω seen here.

## Additional sweep (SV4401A, file DP000011)

Raw data: [`measurements/yagi915_sv4401a_DP000011.s1p`](measurements/yagi915_sv4401a_DP000011.s1p)
(850 MHz–1 GHz, 501 points). Measured with the same SYSJOINT SV4401A. Its Touchstone export
header reads "File created by NanoVNA-F", which comes from the instrument's file-export routine. Plot with [`measurements/plot_s1p.py`](measurements/plot_s1p.py).

> **Note:** the exact conditions of this sweep (calibration plane, choke configuration, U length)
> were not documented. It is included as a further real-world data point.

![SV4401A sweep](measurements/yagi915_sv4401a_DP000011.png)

| Frequency | S11 | Z |
|---|---|---|
| 902 MHz | −12.6 dB | 31.4 − j4.0 Ω |
| 915 MHz | −18.5 dB | 42.0 + j7.6 Ω |
| **Minimum, 920.8 MHz** | **−19.7 dB** | **49.3 + j10.3 Ω** |
| 928 MHz | −17.0 dB | 61.4 + j10.9 Ω |

The Smith chart again shows the coupled-resonance loop around the centre, slightly on the
inductive side, as in the first-attempt sweep.

## Sweep of 2026-12-19 (SV4401A, recorded while filming)

Raw data: [`measurements/yagi915_sv4401a_20261219.s1p`](measurements/yagi915_sv4401a_20261219.s1p)
(800 MHz–1.2 GHz, 500 points, IFBW 6.25 kHz, −12 dBm, OSLT calibration, EDELAY = 0 ps). The
header of this export reads "File created by SV4401A". Screen capture:
[`../images/vna_s11_20261219.jpg`](../images/vna_s11_20261219.jpg).

![SV4401A sweep 2026-12-19](measurements/yagi915_sv4401a_20261219.png)

| Frequency | S11 | Z (at the VNA reference plane) | VSWR |
|---|---|---|---|
| 902 MHz | −13.4 dB | 32.3 + j0.5 Ω | 1.55 |
| 915 MHz | −15.1 dB | 42.5 + j14.7 Ω | 1.43 |
| **Minimum, 930.7 MHz** | **−28.9 dB** | **50.1 + j3.6 Ω** | **1.07** |
| 928 MHz | −24.7 dB | 53.3 + j5.0 Ω | 1.12 |

* −10 dB bandwidth: 881.8–945.1 MHz. −15 dB bandwidth: 914.6–938.7 MHz. The whole ISM band is
  better than −13.4 dB, so the worst-case mismatch loss is about 0.2 dB.
* This is the deepest match recorded with the SV4401A, but the minimum sits about 15 MHz
  above the band centre. The curve shows a shoulder near 915 MHz and a narrow minimum at
  930 MHz: the two coupled resonances (driven element with its L-network, and the hairpin) are
  further apart than in the DP000011 sweep. To centre it, move the whole response down by
  ~15 MHz (driven-element or U length, in 0.5–1 mm steps, watching |S11| live).

### Reference plane: why the Smith chart shows large circles

Out of band, the phase of S11 completes one turn every ~85–90 MHz. That corresponds to a
round-trip delay of τ ≈ 11.2 ns between the calibration plane and the antenna feed
(≈ 1.1 m of coax with VF ≈ 0.66, one way). Out of band the antenna reflects strongly
(|Γ| ≈ 0.55–0.63 at the VNA), and the uncompensated cable rotates that reflection: these are the
large concentric loops. The small loop near the centre is the antenna match.

The DP000011 sweep had τ ≈ 5.5 ns, so the two sweeps were taken on **different reference
planes** (≈ 5.7 ns round trip, roughly 0.55 m of extra cable or adapters; estimated from the
phase slope). Consequences:

* **|S11| is not affected** by a lossless reference-plane shift. The move of the minimum from
  ~920 MHz to 930.7 MHz and its deepening from −20 to −29 dB are real changes of the antenna
  or its surroundings (U, choke and cable position, measurement location).
* **The impedance values are not directly comparable.** Shifting the new sweep by −5.66 ns
  (lossless approximation, [`measurements/compare_reference_plane.py`](measurements/compare_reference_plane.py))
  puts it on the DP000011 plane: Z(915 MHz) ≈ 35.1 + j1.8 Ω, Z(minimum) ≈ 46.5 − j0.1 Ω.
  On that plane the residual problem at 915 MHz is mainly a low R, with X close to zero.
* Near a good match the rotation matters little: at −22 dB (|Γ| = 0.078) Z can only move
  by about ±8 Ω around 50 Ω. Out of band, the marker impedance does not describe the antenna.
* Cable loss makes the S11 read at the VNA look better than at the antenna terminals: roughly
  1–2 dB round trip for ~1 m of RG-174 at 900 MHz.

![Reference-plane comparison](measurements/compare_reference_plane.png)

## Repeatability

All the measurements with a choke installed fall in the same region: a minimum between
~915 and ~931 MHz, and better than about −12 dB across the ISM band. The exact depth and
frequency of the minimum **change from one measurement to the next**. That is expected for a
compact antenna measured in an ordinary room on a short pigtail. Contributing factors include:

* calibration plane and cable (an uncompensated pigtail rotates the trace and adds loss);
* residual common-mode current and the position of the coax;
* nearby objects (bench, hands, walls) within the reactive near field (λ/2π ≈ 52 mm) and the first
  wavelength;
* small mechanical changes at the feed (U shorting bar, joints).

| Measurement | Instrument | S11 minimum | Z at the minimum |
|---|---|---|---|
| Tuning session | VNA (not recorded) | 915 MHz, −27.7 dB | 49 + j3.5 Ω |
| Full-band sweep, first attempt | SYSJOINT SV4401A | 926.05 MHz, −19.0 dB | 45.0 + j9.5 Ω |
| Additional sweep (DP000011) | SYSJOINT SV4401A | 920.8 MHz, −19.7 dB | 49.3 + j10.3 Ω |
| Sweep 2026-12-19 (filming) | SYSJOINT SV4401A | 930.7 MHz, −28.9 dB | 50.1 + j3.6 Ω (τ ≈ 11.2 ns plane) |

The Z column refers to each sweep's own reference plane; the sweeps were not all taken on the
same plane (see the 2026-12-19 section), so compare |S11| rather than Z between rows.

For a repeatable number, calibrate at the end of the pigtail (or enter its delay as EDELAY / port
extension), fix the coax route, and measure
outdoors or with the antenna pointing into free space, at least 1 m away from objects.

## Pattern / gain checks without a chamber

* **F/B.** Put a second antenna 3–5 m away with line of sight. Measure S21 with the VNA, or RSSI with
  a LoRa node, then rotate the Yagi 180°. The model gives about 26–28 dB. Indoors, reflections
  usually limit what you can measure to 15–20 dB.
* **Relative gain.** In the same setup, replace the Yagi with a reference λ/2 dipole. Expect about
  5.5 dB more from the Yagi (7.7 dBi ≈ 5.6 dBd).

Results from more builds are welcome: open an issue with your S11 plot and the final U
length.
