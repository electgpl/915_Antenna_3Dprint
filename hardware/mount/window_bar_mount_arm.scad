// =====================================================================
//  Extension arm: 915 MHz Yagi (boom v3.1) → window bars / grille
//  Press-fit sleeve for the rear tab of the boom (12 x 22 mm), 100 %
//  non-metallic fixing: cable ties through the boom's M4 holes / slots
//  (or nylon M4 screws). The head has crossed V-grooves and cable-tie
//  slots for a VERTICAL or HORIZONTAL bar (round/square, 8–20 mm).
//
//  PRINT ORIENTATION (as modelled): arm axis = X, Z = Yagi element
//  direction (vertical polarisation when the arm is horizontal).
//  No supports: sleeve ceiling = ~12.3 mm bridge (≤ 15); horizontal V
//  with 45° flanks; horizontal tie slots with ≤ 2.5 mm bridges.
//  Slicer: 4 walls, 30 % gyroid. Use PETG/ASA if it gets direct sun.
// =====================================================================

$fn = 48;
eps = 0.2;

show_part = "print";   // "print" | "assembly" (with ghost boom)

/* ---------------- BOOM (from yagi915_boom v3.1) [mm] ---------------- */
boom_w     = 12.0;   // boom width (Y)
boom_h     = 22.0;   // boom height (Z)
boom_ch    = 0.6;    // boom edge chamfer
m4_pos     = [6.0, 24.0];  // boom Ø4.4 holes, measured from its rear end
m4_d       = 4.4;
slot_pos   = 15.0;   // boom cable-tie slots (from the rear end)
slot_y     = 3.4;    // ± Y position of those slots
slot_w     = 4.5;    // slot (X)
slot_t     = 2.0;    // slot (Y)
refl_pos   = 40.0;   // reflector, from the rear end (do NOT cover it)

/* ---------------- SLEEVE [mm] ---------------- */
fit_cl     = 0.15;   // clearance per side (0.1 = tighter; 0.25 = sliding)
sleeve_d   = 30.0;   // insertion depth (covers the holes at 6 and 24 mm)
wall       = 3.0;    // sleeve / arm wall thickness
lead_ch    = 1.0;    // sleeve entry chamfer
groove_w   = 5.0;    // outer groove that seats the cable tie
groove_d   = 0.8;    // groove depth

/* ---------------- ARM [mm] ---------------- */
arm_len    = 100.0;  // free length between sleeve and head (≤ ~115 fits the bed)

/* ---------------- BAR CLAMP HEAD [mm] ---------------- */
head_len   = 24.0;   // head length (X)
head_w     = 30.0;   // head width (Y)
v_width    = 16.0;   // V width at the face (90°): bars 8–20 mm
tie_x      = 2.4;    // tie slot thickness (≥ cable-tie thickness)
tie_len    = 5.5;    // tie slot length (≥ cable-tie width)
tie_z_pos  = [7.0, 21.0];   // horizontal slots (vertical bar): heights
tie_y_pos  = [-9.0, 9.0];   // vertical slots (horizontal bar): Y positions

/* =================== DERIVED — do not edit =================== */
in_w    = boom_w + 2*fit_cl;
in_h    = boom_h + 2*fit_cl;
out_w   = in_w + 2*wall;
out_h   = in_h + 2*wall;
zc      = out_h/2;
v_depth = v_width/2;                         // 90° V
x_arm0  = sleeve_d + wall;                   // end of the sleeve (bottom included)
x_head0 = x_arm0 + arm_len;
x_end   = x_head0 + head_len;
L_tot   = x_end;
x_tie_h = x_end - v_depth - 3.5;             // horizontal slots (Y axis)
x_tie_v = x_end - v_depth - 8.5;             // vertical slots (Z axis)
assert(sleeve_d < refl_pos - 5, "the sleeve would cover the reflector");
assert(sleeve_d > m4_pos[1] + 3, "the sleeve does not cover the rear hole");
assert(L_tot <= 178, "does not fit the A1 mini bed");
assert(x_tie_v - tie_x/2 > x_head0 + 2, "head too short for the slots");
assert(out_h - 2*v_depth > 4, "horizontal V leaves no material in the head");

/* ======================== MODULES ======================== */
module chamfered_bar(sz, c) {
    hull() {
        translate([0, c, c]) cube([sz[0], sz[1]-2*c, sz[2]-2*c]);
        translate([0, 0, c]) cube([sz[0], sz[1], sz[2]-2*c]);
        translate([0, c, 0]) cube([sz[0], sz[1]-2*c, sz[2]]);
    }
}

module body() {
    union() {
        // sleeve + arm (same section)
        translate([0, -out_w/2, 0]) chamfered_bar([x_head0 + eps, out_w, out_h], 1.0);
        // wider head
        translate([x_head0, -head_w/2, 0]) chamfered_bar([head_len, head_w, out_h], 1.0);
    }
}

module sleeve_cavity() {
    // boom socket with entry chamfer
    translate([-eps, -in_w/2, wall]) cube([sleeve_d + eps, in_w, in_h]);
    hull() {
        translate([-eps, -in_w/2 - lead_ch, wall - lead_ch]) cube([eps, in_w + 2*lead_ch, in_h + 2*lead_ch]);
        translate([lead_ch, -in_w/2, wall]) cube([eps, in_w, in_h]);
    }
}

module sleeve_fixings() {
    // vertical holes aligned with the boom's Ø4.4 holes
    for (p = m4_pos) translate([p, 0, -eps]) cylinder(d = m4_d, h = out_h + 2*eps);
    // vertical slots aligned with the boom's cable-tie slots
    for (s = [-1, 1]) translate([slot_pos - slot_w/2, s*slot_y - slot_t/2, -eps])
        cube([slot_w, slot_t, out_h + 2*eps]);
    // outer grooves (seat the cable tie around the sleeve)
    for (p = concat(m4_pos, [slot_pos])) translate([p - groove_w/2, 0, 0]) difference() {
        translate([0, -out_w/2 - 1, -1]) cube([groove_w, out_w + 2, out_h + 2]);
        translate([-eps, -out_w/2 + groove_d, groove_d]) cube([groove_w + 2*eps, out_w - 2*groove_d, out_h - 2*groove_d]);
    }
}

module head_cutouts() {
    // vertical V (vertical bar): 90° groove on the end face, Z axis
    translate([x_end, 0, -eps]) linear_extrude(out_h + 2*eps)
        polygon([[eps, -v_width/2 - eps], [eps, v_width/2 + eps], [-v_depth, 0]]);
    // horizontal V (horizontal bar): Y axis, 45° flanks (no supports)
    translate([x_end, -head_w/2 - eps, zc]) rotate([-90, 0, 0]) linear_extrude(head_w + 2*eps)
        polygon([[eps, -v_width/2 - eps], [eps, v_width/2 + eps], [-v_depth, 0]]);
    // horizontal slots (Y axis) → cable tie around a VERTICAL bar
    for (z = tie_z_pos) translate([x_tie_h - tie_x/2, -head_w/2 - eps, z - tie_len/2])
        cube([tie_x, head_w + 2*eps, tie_len]);
    // vertical slots (Z axis) → cable tie around a HORIZONTAL bar
    for (y = tie_y_pos) translate([x_tie_v - tie_x/2, y - tie_len/2, -eps])
        cube([tie_x, tie_len, out_h + 2*eps]);
}

module engraving() {
    translate([x_arm0 + arm_len/2, 0, out_h - 0.6])
        linear_extrude(0.6 + eps)
            text("ELECTGPL YAGI 915", size = 4.5, halign = "center", valign = "center",
                 font = "Liberation Sans:style=Bold");
}

module mount_arm() {
    difference() {
        body();
        sleeve_cavity();
        sleeve_fixings();
        head_cutouts();
        engraving();
    }
}

module ghost_boom() {
    translate([-60, -boom_w/2, wall + fit_cl]) cube([60 + sleeve_d, boom_w, boom_h]);
    translate([sleeve_d - refl_pos, 0, wall + fit_cl + boom_h/2 - 80.8])
        cylinder(d = 2.26, h = 161.6);
}

/* ======================== SELECTOR ======================== */
if (show_part == "print") {
    translate([-L_tot/2, 0, 0]) mount_arm();
} else if (show_part == "assembly") {
    mount_arm();
    %ghost_boom();
}
