// =====================================================================
//  Assembly / exploded views of the 915 MHz Yagi (boom v3.1) for docs
//  and video. Not a printable part.
//
//  t = 0 → fully exploded, t = 3 → fully assembled:
//    0–1  reflector and director slide into their holes (from +Z)
//    1–2  pre-soldered driven element + hairpin + coax snap in from +Y
//    2–3  choke spool moves to its slot on the +Y face
//  Render a still:   openscad -D t=0 -o exploded.png assembly_views.scad
//  Render frames:    sweep t from 0 to 3 (see make_assembly_animation.sh)
// =====================================================================

use <../boom/yagi915_boom.scad>
use <../choke/rg174_choke_spool.scad>

t = 0;            // animation parameter 0..3

$fn = 40;

// --- geometry (same values as yagi915_boom.scad v3.1) [mm] ---
x_ref = 0.0;  x_de = 66.1;  x_dir = 115.0;
L_ref = 161.6;  L_dir = 136.8;  L_de = 146.8;  gap = 6.0;
d_wire = 2.26;  hp_wire = 1.0;  hp_len = 12.1;  d_coax = 2.8;
boom_w = 12.0;  boom_h = 22.0;  zc = boom_h/2;
choke_x = 48.0;  choke_R = 8.8;  // spool flange radius

// --- explode distances [mm] ---
lift_elem = 45;    // reflector / director lifted along +Z
pull_de   = 55;    // driven-element assembly pulled along +Y
pull_ch   = 105;   // choke spool pulled along +Y

function ease(u) = let(v = min(max(u, 0), 1)) v*v*(3 - 2*v);

e_el = 1 - ease(t);        // 1 = exploded
e_de = 1 - ease(t - 1);
e_ch = 1 - ease(t - 2);

module copper() color([0.80, 0.50, 0.25]) children();

module element(x, L, dz) {
    copper() translate([x, 0, zc - L/2 + dz]) cylinder(d = d_wire, h = L);
}

module de_assembly() {
    half = (L_de - gap)/2;
    copper() {
        translate([x_de, 0, zc + gap/2]) cylinder(d = d_wire, h = half);
        translate([x_de, 0, zc - gap/2 - half]) cylinder(d = d_wire, h = half);
        // hairpin U towards −Y
        for (s = [-1, 1]) translate([x_de, 0, zc + s*gap/2])
            rotate([90, 0, 0]) cylinder(d = hp_wire, h = hp_len);
        translate([x_de, -hp_len, zc - gap/2]) cylinder(d = hp_wire, h = gap);
    }
    // solder joints
    color("Silver") for (s = [-1, 1]) translate([x_de, 0, zc + s*gap/2]) sphere(d = 2.8);
    // RG-174 pigtail towards +Y
    color([0.15, 0.15, 0.15]) translate([x_de, 1.5, zc]) rotate([-90, 0, 0]) cylinder(d = d_coax, h = 45);
}

// boom (printed part)
color([0.30, 0.55, 0.85]) boom();

// reflector and director
element(x_ref, L_ref, lift_elem*e_el);
element(x_dir, L_dir, lift_elem*e_el);

// snap-in driven element assembly
translate([0, pull_de*e_de, 0]) de_assembly();

// choke spool against the +Y face
color([0.95, 0.75, 0.20])
    translate([choke_x - 45*e_ch, boom_w/2 + choke_R + pull_ch*e_ch, 0]) spool();
