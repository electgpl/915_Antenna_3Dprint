# Simulations

Two independent solvers were used:

| | NEC-2 (`nec/yagi915_nec.py`) | openEMS FDTD (`openems/yagi915_openems.py`) |
|---|---|---|
| Method | Method of moments, thin wires | Finite-difference time domain, full 3D |
| Wires | Round, r = 1.13 mm | PEC square bars of equivalent radius (1.92 mm and 0.85 mm sides) |
| Hairpin | Ideal 12.2 nH shunt inductor | Physical Ø1 mm U, 12.1 mm long, 6 mm leg spacing |
| Feed | Voltage source on a ~7 mm centre segment | 50 Ω lumped port across the 6 mm gap |
| Run time | seconds | ~5 min (EDGE_RES 0.6) to ~15 min (EDGE_RES 0.3) on 2 cores |

Neither model includes the PLA boom or the coax: both assume an ideal choke.

## Results at 915 MHz

| Quantity | NEC-2 | openEMS | Measured prototype |
|---|---|---|---|
| Directivity / gain | 7.72 dBi | 7.70 dBi | — |
| F/B | 27.5 dB | 27.7 dB | — |
| Direct feed, Z at 915 MHz | 36.9 − j6.1 Ω | 39.0 − j9.3 Ω | — |
| Hairpin feed, S11 minimum | 915 MHz | 938 MHz (nominal 12.1 mm U) | **915 MHz, −27.7 dB, 49 + j3.5 Ω** (U tuned on the bench) |

![NEC vs openEMS vs measurement](nec_vs_openems.png)

How to read this comparison:

* **The array itself agrees.** Pattern, directivity and F/B match within 0.1 dB and 0.2 dB. The
  direct-fed impedance agrees to within about 1 % in frequency.
* **The hairpin is where the models differ.** NEC treats the hairpin as an ideal lumped inductor.
  openEMS models the real U: the corners, the 6 mm gap region and the coupling between the port and
  the legs. With the nominal 12.1 mm U, openEMS puts the match at 938 MHz. This is the practical reason
  the U is built adjustable and tuned with a VNA. The prototype, tuned on the bench, sits exactly at 915 MHz.
* The NEC element dimensions were used unmodified on the prototype. Only the hairpin needed
  adjusting.

### NEC-2 plots

| S11, gain and F/B | Smith chart | Pattern |
|---|---|---|
| ![](nec/results/nec_s11_vswr.png) | ![](nec/results/nec_smith.png) | ![](nec/results/nec_pattern.png) |

### openEMS plots (hairpin, 12.1 mm U)

| S11 | Smith chart | Directivity pattern |
|---|---|---|
| ![](openems/results/oems_s11_hp12.1.png) | ![](openems/results/oems_smith_hp12.1.png) | ![](openems/results/oems_pattern_hp12.1.png) |

## Running NEC-2

```bash
pip install necpp numpy matplotlib
python3 nec/yagi915_nec.py
```

Edit the configuration block at the top of the script to change lengths, spacings or the
hairpin inductance.

## Running openEMS

Configuration lives at the top of the script, and can be overridden with environment
variables:

| Variable | Default | Meaning |
|---|---|---|
| `HAIRPIN_LEN` | 12.1 | U length in mm, dipole axis → shorting bar |
| `USE_HAIRPIN` | 1 | `0` = direct feed with the 151.1 mm dipole |
| `NEAR_RES` | 2.5 | max cell (mm) inside the antenna volume |
| `EDGE_RES` | 0.6 | cell (mm) at metal edges, thirds rule. The published results used 0.3 |

```bash
python3 openems/yagi915_openems.py
HAIRPIN_LEN=10.5 python3 openems/yagi915_openems.py
USE_HAIRPIN=0 python3 openems/yagi915_openems.py
python3 compare_nec_openems.py           # overlay plot
```

Convergence check (hairpin, 12.1 mm U):

| NEAR_RES / EDGE_RES (mm) | S11 minimum | Dmax | F/B |
|---|---|---|---|
| 3.5 / 0.6 | 939.5 MHz | — | — |
| 2.5 / 0.6 | 940.0 MHz | 7.64 dBi | 25.8 dB |
| 2.5 / 0.3 | 938.0 MHz | 7.70 dBi | 27.7 dB |

Modelling notes:

* The **thirds rule** is applied at every metal edge (one mesh line d/3 inside and one 2d/3 outside).
  Without it the result drifted by more than 1 % with mesh density.
* The domain extends 280 mm (≈ λ/2 of air plus an 8-cell PML) beyond the antenna on every side.
  An early version with ~90 mm of margin had the PML inside the reactive near field. That gave
  60 % "efficiency" for a PEC antenna and a wrong F/B.
* The NF2FF `center` argument is given in **metres**, not in drawing units.
* Prad and Dmax are integrated over a full sphere. The E/H-plane cuts are then normalised to that
  Dmax. Integrating over a single cut gives meaningless Prad values.

### E-field animation

`yagi915_field_dump.py` runs the same model and stores the complex E-field phasor at 915 MHz
on two planes: the E-plane (y = 0) and an H-plane cut at z = 30 mm. `make_field_animation.py`
turns it into a looping 1080p video of the instantaneous field Re{Ez·e^(jφ)}, sweeping φ over one
RF period.

```bash
python3 openems/yagi915_field_dump.py      # ~10 min, writes results/fields/E_xz.h5, E_xy.h5
python3 openems/make_field_animation.py    # writes images/video/yagi915_efield.mp4
```

![E-field](../images/video/yagi915_efield_still.png)

### Installing openEMS on Ubuntu 24.04 (what was used here)

```bash
sudo apt install build-essential cmake git libhdf5-dev libvtk9-dev libboost-all-dev \
     libcgal-dev libtinyxml-dev cython3
git clone --recursive https://github.com/thliebig/openEMS-Project.git
cd openEMS-Project
for d in fparser CSXCAD openEMS; do
  (mkdir -p $d/build && cd $d/build && \
   cmake .. -DCMAKE_INSTALL_PREFIX=$HOME/opt/openEMS -DFPARSER_ROOT_DIR=$HOME/opt/openEMS \
            -DCSXCAD_ROOT_DIR=$HOME/opt/openEMS && make -j && make install)
done
export LD_LIBRARY_PATH=$HOME/opt/openEMS/lib
(cd CSXCAD/python && CSXCAD_INSTALL_PATH=$HOME/opt/openEMS pip install . --no-build-isolation)
(cd openEMS/python && OPENEMS_INSTALL_PATH=$HOME/opt/openEMS CSXCAD_INSTALL_PATH=$HOME/opt/openEMS \
     pip install . --no-build-isolation)
pip install h5py matplotlib numpy
```

On Windows, use the prebuilt openEMS package from the official site and its bundled Python
bindings, or run the script under WSL.
