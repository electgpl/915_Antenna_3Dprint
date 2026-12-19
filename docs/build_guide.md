# Build guide

## Tools

* 3D printer (designed for a Bambu Lab A1 mini; any printer with a bed of 170 mm or more works)
* Soldering iron, flux, solder
* Calipers, side cutters, file
* **A VNA** (NanoVNA, LiteVNA or a lab VNA) to tune the hairpin. Without one you can build the
  nominal dimensions, but you cannot verify the match or the choke.

## Printed parts

| Part | File | Material | Settings |
|---|---|---|---|
| Boom | `hardware/boom/yagi915_boom.stl` | PLA (indoor) / PETG or ASA (outdoor) | 0.2 mm layers, 4 walls, 25 % gyroid, no supports |
| Choke spool | `hardware/choke/rg174_choke_spool.stl` | PLA / PETG | 0.2 mm layers, axis vertical, no supports |
| Window-bar mount (optional) | `hardware/mount/window_bar_mount_arm.stl` | PETG / ASA | 4 walls, 30 % gyroid, no supports |

All parts print in the orientation they are modelled in. The STLs are exported from the
`.scad` files. Every dimension is a named parameter at the top of each file, with units.

Useful parameters:

| File | Parameter | Use |
|---|---|---|
| `yagi915_boom.scad` | `d_wire` | measured diameter of your (tinned) element wire |
| `yagi915_boom.scad` | `neck_int` | snap-in interference: 0.1 if too tight, 0.3 if loose |
| `rg174_choke_spool.scad` | `Dc`, `pitch`, `n_groove` | coil geometry |
| `window_bar_mount_arm.scad` | `fit_cl` | sleeve fit on the boom |
| `window_bar_mount_arm.scad` | `arm_len` | distance to the grille (≤ ~115 mm fits the bed) |

## Bill of materials

| Qty | Item | Notes |
|---|---|---|
| ~0.5 m | RG-213 (only the centre conductor is used) | 7 × 0.75 mm Cu, Ø2.26 mm |
| ~60 mm | Ø1 mm bare copper wire | hairpin |
| 1 | RG-174 (or better RG-316) pigtail with SMA | feed line; ~1 dB/m at 1 GHz, keep it short |
| 2 | M4 screws + nuts (nylon if possible) | mast bracket, optional |
| 4–6 | 2.5 mm cable ties | choke, coax, mount |
| — | Two-part epoxy | fix the feed after tuning |

## Element dimensions

| Element | Finished length | Cut length |
|---|---|---|
| Reflector | 161.6 mm | 163.5 mm |
| Director | 136.8 mm | 138.5 mm |
| Driven element, 2 halves | 70.4 mm each (146.8 tip-to-tip with a 6.0 mm gap) | 72 mm each |
| Driven element, direct feed (no hairpin) | 151.1 mm tip-to-tip | — |

See `docs/drawings/assembly_drawing_v3.1.pdf` for the full dimensioned drawing. Print it at
100 % scale: views 1 and 2 are 1:1 and can be used as cutting templates.

## Assembly

![Assembly](../images/boom_assembly.png)

1. **Prepare the wire.** Strip the RG-213, pull the centre conductor straight (clamp one end and
   stretch it slightly) and tin it along its full length. Measure its diameter and set `d_wire` if
   it differs from 2.26 mm.
2. **Cut the elements** to the cut lengths above, then file the ends square.
3. **Reflector and director.** Push them through their holes until they are centred: the same
   length should stick out on both sides of the boom. A drop of CA glue holds them.
4. **Pre-assemble the driven element OUTSIDE the boom**, on a heat-proof surface. PLA softens
   at about 60 °C, so never solder inside the boom.
   * Align the two halves with a 6.0 mm gap; a 6 mm drill bit makes a good spacer.
   * Solder the coax: **centre to the upper half, braid to the lower half**. With the joints made
     outside, the coax only needs a short strip and no braid is lost.
   * Solder the hairpin U with **long legs (~20 mm)** to the same two terminals. Legs 6 mm apart,
     in the plane perpendicular to the dipole, pointing away from the coax.
5. **Snap it in.** Insert the assembly from the +Y face (the side with the cable-tie slots),
   **U first**. The U passes through the window and comes out on −Y, and the dipole clicks
   into the keyhole seat on the boom axis. The coax comes out on +Y.

   | +Y face (coax side) | −Y face (hairpin side) |
   |---|---|
   | ![+Y](../images/feed_plus_y.png) | ![−Y](../images/feed_minus_y.png) |

6. **Choke.** Wind **1.75 turns** of the RG-174 on the printed spool, axis parallel to the
   elements. Tie it against the +Y face through the slot 48 mm from the reflector. Keep the coax
   between the feed and the spool short and on the symmetry plane.

   ![Choke spool](../images/choke_spool.png)

7. **Tune** (see `tuning_and_measurements.md`): slide a temporary shorting bar along the U legs
   until S11 crosses 50 Ω, then solder the final bar and cut the excess. If you need to work on the
   feed, unclip the assembly from the boom.
8. **Fix it.** Fill the window with epoxy after tuning. It locks the feed and restores the
   stiffness of the boom at that section.

## Optional: window-bar mount

The arm takes the rear tab of the boom in a press-fit sleeve. It is held by cable ties through
the boom's own M4 holes and slots, or by nylon M4 screws, so no metal is added near the antenna.
The head has crossed 90° V-grooves and tie slots, and fits vertical or horizontal bars of 8–20 mm.

| Arm with boom | Bar clamp head |
|---|---|
| ![Mount](../images/mount_arm.png) | ![Head](../images/mount_head.png) |

With the arm horizontal the elements are vertical, giving the usual vertical polarisation for
LoRa / Meshtastic. Rotate the arm 90° on a vertical bar for horizontal polarisation.
