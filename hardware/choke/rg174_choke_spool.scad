// =====================================================================
//  Spool for a RESONANT common-mode choke — RG-174 — 915 MHz
//  1.75–2.5 turns of RG-174 (Ø2.8 mm) on a fixed-pitch helical former
//  → repeatable self-resonance.
//
//  NEC-2 estimate (Ø2.0 mm braid, series-thru fixture, NO dielectric):
//    Dc = 10.8 mm (diameter to the coax axis), pitch 4.0 mm
//      1.75 turns → SRF ≈ 1040 MHz   |  2.00 turns → SRF ≈ 890 MHz
//  The PVC jacket and the PLA add inter-turn capacitance → the real SRF
//  drops (estimated 10–15 %). Start with 1.75 turns, measure and adjust
//  in 1/4-turn steps (exit slots every 90° in the top flange).
//
//  NOTE: the coax bend radius here (5.4 mm to the axis ≈ 1.9 x OD) is
//  below the RG-174 static minimum (~12–14 mm). Fix it in place, do not
//  rewind it repeatedly, or use RG-316 (PTFE) instead.
//
//  Print: axis vertical, no supports (helical rib with 45° flanks, top
//  flange with a 45° chamfer underneath). PLA, 0.2 mm layer.
// =====================================================================

$fn = 64;
eps = 0.2;

show_part = "print";   // "print" | "assembly" (with ghost coax)

/* ---------------- COIL [mm] ---------------- */
d_coax    = 2.8;    // RG-174 outer Ø
Dc        = 10.8;   // coil Ø measured to the coax axis (electrical parameter)
pitch     = 4.0;    // turn pitch (centre to centre)
n_groove  = 2.75;   // available groove turns (use 1.75–2.5)
n_ghost   = 1.75;   // ghost coax turns ("assembly" view)

/* ---------------- HELICAL RIB [mm] ---------------- */
rib_h     = 1.4;    // radial rib height (≈ coax radius)
rib_top   = 0.6;    // crest width (z)
seg_turn  = 64;     // sweep segments per turn

/* ---------------- FLANGES AND MOUNTING [mm] ---------------- */
flange_t   = 2.0;   // flange thickness
flange_ext = 2.0;   // flange overhang beyond the coil outer Ø
bore_d     = 5.0;   // axial bore (cable tie to the boom)
exit_w     = d_coax + 0.4;  // coax exit slot width
n_exit     = 4;     // exit slots in the top flange (every 90°)

/* =================== DERIVED — do not edit =================== */
rib_b    = rib_top + 2*rib_h;                // rib base (45° flanks)
w0       = pitch - rib_b;                    // valley floor
h_c      = d_coax/2*sqrt(2) - w0/2;          // coax axis above the core (90° V)
R_core   = Dc/2 - h_c;                       // core radius
R_out    = R_core + rib_h;                   // rib outer radius
H_coil   = n_groove*pitch + rib_b;           // wound section height
R_flange = Dc/2 + d_coax/2 + flange_ext;
H_cone   = R_flange - R_core;                // 45° chamfer under the top flange
H_tot    = 2*flange_t + H_coil + H_cone;
z_coax0  = flange_t + w0/2 + d_coax/2;       // coax axis at the start
z_rib0   = z_coax0 + pitch/2 - rib_b/2;      // rib centred between turns
assert(w0 > 0, "pitch too small for the rib");
assert(R_core - bore_d/2 >= 1.2, "core wall < 1.2 mm");

/* ======================== MODULES ======================== */
// helical sweep of an (r,z) profile around Z
module helix_profile(profile, turns, p, segs) {
    K  = ceil(turns*segs);
    np = len(profile);
    pts = [for (k = [0:K]) let(a = 360*turns*k/K, dz = p*turns*k/K)
             for (q = profile) [q[0]*cos(a), q[0]*sin(a), q[1] + dz]];
    faces = concat(
        [for (k = [0:K-1]) for (i = [0:np-1])
            let(a0 = k*np + i, a1 = k*np + (i+1)%np,
                b0 = (k+1)*np + i, b1 = (k+1)*np + (i+1)%np)
            [a0, b0, b1, a1]],
        [[for (i = [0:np-1]) i]],
        [[for (i = [np-1:-1:0]) K*np + i]]);
    polyhedron(points = pts, faces = faces, convexity = 10);
}

module rib() {
    profile = [[R_core - eps, 0],
               [R_out, rib_h],
               [R_out, rib_h + rib_top],
               [R_core - eps, rib_b]];
    helix_profile(profile, n_groove, pitch, seg_turn);
}

module spool() {
    z_top = flange_t + H_coil;               // end of the wound section
    difference() {
        union() {
            // bottom flange (on the bed)
            cylinder(r = R_flange, h = flange_t);
            // core
            translate([0, 0, flange_t - eps]) cylinder(r = R_core, h = H_coil + 2*eps);
            // helical rib trimmed to the wound section
            intersection() {
                translate([0, 0, z_rib0]) rib();
                translate([0, 0, flange_t - eps]) cylinder(r = R_out + 1, h = H_coil + 2*eps);
            }
            // 45° chamfer + top flange (no overhang)
            translate([0, 0, z_top - eps]) cylinder(r1 = R_core, r2 = R_flange, h = H_cone + eps);
            translate([0, 0, z_top + H_cone - eps]) cylinder(r = R_flange, h = flange_t + eps);
        }
        // axial bore
        translate([0, 0, -eps]) cylinder(d = bore_d, h = H_tot + 2*eps);
        // entry slot in the bottom flange (aligned with the start of the valley)
        translate([Dc/2 - d_coax/2, -exit_w/2, -eps]) cube([R_flange, exit_w, flange_t + 2*eps]);
        // exit slots in the top flange every 360/n_exit
        for (i = [0:n_exit-1]) rotate([0, 0, i*360/n_exit])
            translate([Dc/2 - d_coax/2, -exit_w/2, z_top - eps])
                cube([R_flange, exit_w, H_cone + flange_t + 2*eps]);
    }
}

module ghost_coax() {
    profile = [for (a = [0:30:330]) [Dc/2 + d_coax/2*cos(a), d_coax/2*sin(a)]];
    translate([0, 0, z_coax0]) helix_profile(profile, n_ghost, pitch, 48);
}

/* ======================== SELECTOR ======================== */
spool();
if (show_part == "assembly") %color("gray") ghost_coax();
