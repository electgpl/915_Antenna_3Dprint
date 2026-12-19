// =====================================================================
//  3-element Yagi-Uda boom — 915 MHz (ISM 902–928 MHz) — v3.1
//  Elements: RG-213 centre conductor (7 x 0.75 mm Cu, Ø2.26 mm)
//  Printer: Bambu Lab A1 mini (180x180x180) — PLA/PETG, 0.2 mm layer, 0.4 mm nozzle
//
//  v3: SNAP-IN DRIVEN ELEMENT. The driven element + hairpin + coax assembly
//  is soldered OUTSIDE the boom and pressed into a vertical slot open towards
//  +Y, with a short retention neck (keyhole) that locks it on the boom axis.
//  A central window goes THROUGH the boom along Y for the solder joints:
//  the coax exits on +Y and the hairpin crosses the boom and exits on −Y
//  (it is tuned from outside). When inserting from +Y the U goes first
//  through the window and pops out on −Y.
//
//  L-network (hairpin): DE 146.8 mm (2 x 70.4, 6 mm gap) + Ø1 mm Cu U,
//  legs 6 mm apart, ~12 mm from the terminals (≈12.2 nH).
//  NEC-2: VSWR ≤ 1.34 @ 902–928 MHz, 7.7 dBi, F/B 28 dB.
//
//  PRINT ORIENTATION (as modelled): boom lying flat, boom axis = X,
//  elements along Z. No supports: slot and holes are vertical; the window
//  ceiling is a pocket_x = 10 mm bridge (≤ 15 mm) on both faces.
//  Slicer: 4 walls, 25 % gyroid.
// =====================================================================

$fn = 60;
eps = 0.2;

show_part = "print";   // "print" | "boom" | "assembly"
                       // "assembly" = fit check with ghost elements (%)

/* ---------------- ELEMENTS (NEC output) [mm] ---------------- */
x_ref   = 0.0;     // reflector position
x_de    = 66.1;    // driven element position
x_dir   = 115.0;   // director position
L_ref   = 161.6;   // reflector length
L_de    = 151.1;   // driven element length, direct feed (no hairpin)
L_dir   = 136.8;   // director length

d_wire  = 2.26;    // RG-213 centre conductor Ø (measure it: 7-strand)
hole_cl = 0.25;    // hole oversize (FDM prints holes undersized)
hole_ch = 0.6;     // hole entry chamfer

/* ---------------- BOOM [mm] ---------------- */
boom_w   = 12.0;   // width (Y)
boom_h   = 22.0;   // height (Z)
end_fwd  = 12.0;   // material in front of the director
chamf    = 0.6;    // edge chamfer

/* ---------------- SNAP-IN DRIVEN ELEMENT [mm] ---------------- */
feed_gap   = 6.0;  // gap between dipole halves (= hairpin leg spacing)
slot_cl    = 0.25; // entry slot clearance (width = d_wire + slot_cl)
neck_int   = 0.20; // neck interference (neck width = d_wire − neck_int)
neck_len   = 0.8;  // neck length along Y (short → clicks without shaving PLA)
seat_cl    = 0.25; // seat clearance on the axis (Ø = d_wire + seat_cl)
pocket_x   = 10.0; // through-window width (X) = bridge span
pocket_h   = 10.0; // through-window height (Z) ≥ gap + leg Ø + solder

/* ---------------- HAIRPIN / BETA MATCH [mm] ---------------- */
use_hairpin = true;  // only affects the ghosts and the DE length
hp_wire    = 1.0;  // U wire Ø (Cu)
hp_len     = 12.1; // NEC nominal length (ideal inductor) → tune with a VNA
                   //  the U pops out on −Y from boom_w/2 = 6 mm off the axis
L_de_hp    = 146.8;// DE length for the hairpin L-network
d_coax     = 2.8;  // RG-174 / RG-316 Ø (ghost only)

/* ---------------- REAR MOUNT [mm] ---------------- */
tab_len    = 40.0; // tab length behind the reflector
tab_gap    = 10.0; // reflector → start of the mounting area
m4_d       = 4.4;  // M4 clearance hole
m4_pitch   = 18.0; // M4 hole spacing
tie_w      = 4.5;  // cable-tie slot (X)
tie_t      = 2.0;  // cable-tie slot (Y)

/* ---------------- COAX / CHOKE TIE SLOTS [mm] ---------------- */
coax_tie_x = [22.0, 48.0];   // 48 = choke spool (axis Z, against the +Y face)
coax_tie_y = boom_w/2 - 2.6; // +Y face (coax side)

/* ---------------- ENGRAVING [mm] ---------------- */
txt      = "ELECTGPL 915";
txt_size = 3.0;
txt_dep  = 0.6;

/* =================== DERIVED — do not edit =================== */
x0      = x_ref - tab_len;
x1      = x_dir + end_fwd;
boom_l  = x1 - x0;
zc      = boom_h/2;
hole_d  = d_wire + hole_cl;
slot_w  = d_wire + slot_cl;
neck_w  = d_wire - neck_int;
seat_d  = d_wire + seat_cl;
neck_y0 = seat_d/2;                  // the neck starts at the seat edge
L_de_ef = use_hairpin ? L_de_hp : L_de;
de_half = (L_de_ef - feed_gap)/2;
m4_x    = [x_ref - tab_gap - (tab_len - tab_gap)/2 - m4_pitch/2,
           x_ref - tab_gap - (tab_len - tab_gap)/2 + m4_pitch/2];
tie_mx  = x_ref - tab_gap - (tab_len - tab_gap)/2;
assert(boom_l <= 175, "Boom does not fit the A1 mini bed");
assert(pocket_h >= feed_gap + hp_wire + 2, "window too small");
assert(pocket_x <= 15, "window bridge > 15 mm");
assert(neck_y0 + neck_len < boom_w/2 - 1, "neck outside the boom");

/* ======================== MODULES ======================== */
module chamfered_box(sz, c) {
    hull() {
        translate([c,c,0])     cube([sz[0]-2*c, sz[1]-2*c, sz[2]]);
        translate([0,c,c])     cube([sz[0], sz[1]-2*c, sz[2]-2*c]);
        translate([c,0,c])     cube([sz[0]-2*c, sz[1], sz[2]-2*c]);
    }
}

module vertical_hole(x, y, d, h) {
    translate([x, y, -eps]) cylinder(d = d, h = h + 2*eps);
    translate([x, y, -eps]) cylinder(d1 = d + 2*hole_ch, d2 = d, h = hole_ch + eps);
    translate([x, y, h - hole_ch]) cylinder(d1 = d, d2 = d + 2*hole_ch, h = hole_ch + eps);
}

// 2D (XY) keyhole profile: seat + neck + entry slot with lead-in
module keyhole_2d() {
    circle(d = seat_d);
    translate([-neck_w/2, 0]) square([neck_w, neck_y0 + neck_len]);
    translate([-slot_w/2, neck_y0 + neck_len]) square([slot_w, boom_w/2 - neck_y0 - neck_len + eps]);
    // V lead-in on the +Y face
    translate([0, boom_w/2]) polygon([[-slot_w/2 - 1.0, eps], [slot_w/2 + 1.0, eps],
                                      [slot_w/2, -1.0], [-slot_w/2, -1.0]]);
}

module de_slot() {
    translate([x_de, 0, -eps]) linear_extrude(boom_h + 2*eps) keyhole_2d();
}

module feed_window() {
    translate([x_de - pocket_x/2, -boom_w/2 - eps, zc - pocket_h/2])
        cube([pocket_x, boom_w + 2*eps, pocket_h]);
}

module body() {
    translate([x0, -boom_w/2, 0]) chamfered_box([boom_l, boom_w, boom_h], chamf);
}

module cutouts() {
    vertical_hole(x_ref, 0, hole_d, boom_h);
    vertical_hole(x_dir, 0, hole_d, boom_h);
    de_slot();
    feed_window();
    for (x = m4_x) vertical_hole(x, 0, m4_d, boom_h);
    for (s = [-1, 1])
        translate([tie_mx - tie_w/2, s*(boom_w/2 - 1.6 - tie_t/2) - tie_t/2, -eps])
            cube([tie_w, tie_t, boom_h + 2*eps]);
    for (x = coax_tie_x)
        translate([x - tie_w/2, coax_tie_y - tie_t/2, -eps])
            cube([tie_w, tie_t, boom_h + 2*eps]);
    translate([(x_de + pocket_x/2 + x_dir - hole_d)/2, 0, boom_h - txt_dep])
        linear_extrude(txt_dep + eps)
            text(txt, size = txt_size, halign = "center", valign = "center",
                 font = "Liberation Sans:style=Bold");
}

module boom() { difference() { body(); cutouts(); } }

module ghosts() {
    for (p = [[x_ref, L_ref], [x_dir, L_dir]])
        translate([p[0], 0, zc - p[1]/2]) cylinder(d = d_wire, h = p[1]);
    translate([x_de, 0, zc + feed_gap/2]) cylinder(d = d_wire, h = de_half);
    translate([x_de, 0, zc - feed_gap/2 - de_half]) cylinder(d = d_wire, h = de_half);
    if (use_hairpin) {
        for (s = [-1, 1]) translate([x_de, 0, zc + s*feed_gap/2])
            rotate([90, 0, 0]) cylinder(d = hp_wire, h = hp_len);      // towards −Y
        translate([x_de, -hp_len, zc - feed_gap/2]) cylinder(d = hp_wire, h = feed_gap);
    }
    // coax on the symmetry plane (z = zc), exiting towards +Y
    translate([x_de, 1.6, zc]) rotate([-90, 0, 0]) cylinder(d = d_coax, h = 24);
}

/* ======================== SELECTOR ======================== */
if (show_part == "print" || show_part == "boom") {
    translate([-(x0 + x1)/2, 0, 0]) boom();
} else if (show_part == "assembly") {
    boom();
    %ghosts();
}
