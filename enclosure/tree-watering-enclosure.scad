// Tree Watering Controller - parametric enclosure
//
// Wall-mounted. The base (back) sits against the wall, the lid faces out, and
// every connector exits the BOTTOM wall so water can't run into the box.
//
// Parts (set `part` or use the -D flag from build.sh):
//   "box"       base with standoffs, connector holes, mounting ears   (PETG/ASA)
//   "lid"       front panel with LED, button, buzzer grille           (PETG/ASA)
//   "gasket"    lid seal                                              (TPU 95A)
//   "tube_clip" holds the pump tube on the tree-stand rim             (PETG)
//
// Connectors: J1 PUMP (GX12-2), J3 RES (GX12-3, optional), J2 STAND (GX12-3), J0 12V DC jack.
//   "assembly"  everything in place, for previews
//
// Print: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25% gyroid.
// Hardware: 4x M3x5.7 heat-set inserts, 4x M3x10 button-head screws,
//           4x M3x6 thread-forming screws (perfboard), 2x #8 / 4 mm wall screws.

part = "assembly";

/* [Box] */
inner_l = 150;          // X: interior length
inner_w = 95;           // Y: interior width (connector wall is Y=0)
inner_h = 42;           // Z: interior depth, back to lid
wall = 2.5;             // 6 perimeters at 0.42 mm
floor_t = 2.4;
corner_r = 6;

/* [Lid] */
lid_t = 3.5;
lip_h = 4;              // locating lip that drops inside the walls
lip_t = 1.6;
fit = 0.3;              // clearance between lip and walls
gasket_w = 1.8;
gasket_d = 1.2;         // groove depth; gasket is printed gasket_d + 0.6 tall

/* [Screws and inserts] */
boss_d = 9;
insert_d = 4.0;         // M3 heat-set insert hole
insert_depth = 6;
screw_clear = 3.4;
screw_head_d = 6.5;
screw_head_h = 1.8;

/* [Perfboard 70x50] */
pcb_l = 70;
pcb_w = 50;
pcb_hole_inset = 2.5;   // hole centre from board edge
pcb_at = [12, 32];      // interior XY of board corner
standoff_h = 6;
standoff_d = 6.5;
standoff_hole = 2.7;    // M3 thread-forming

/* [Buck converter bay] */
buck_l = 44;            // LM2596 module 43x21 (MP1584 also fits)
buck_w = 22;
buck_at = [96, 44];
bay_wall = 1.6;
bay_h = 5;

/* [Connectors, bottom wall, left to right] */
// [label, hole diameter]  GX12 = 12 mm, panel DC jack = 11 mm (check yours)
connectors = [["PUMP", 12.2], ["RES", 12.2], ["STAND", 12.2], ["12V", 11.2]];
conn_pitch = 30;
conn_z = floor_t + inner_h * 0.55;
weep_hole_d = 2.2;      // condensation drain at the lowest corner

/* [Front panel] */
led_d = 5.2;
led_at = [128, 74];
button_d = 12.2;        // 12 mm panel-mount momentary
button_at = [128, 46];
buzzer_d = 12.4;        // 12 mm active buzzer, press-fit from inside
buzzer_at = [100, 74];

/* [Mounting ears] */
ear_l = 14;
ear_w = 30;
ear_t = 4;
ear_hole = 4.5;

/* [Tube clip] */
tube_od = 10;           // measure your tubing
rim_t = 4;              // tree stand rim thickness
rim_drop = 18;          // how far the hook reaches down the rim

$fn = 64;

outer_l = inner_l + 2 * wall;
outer_w = inner_w + 2 * wall;
outer_h = floor_t + inner_h;
boss_c = wall + boss_d / 2 - 0.5;   // boss centre inset from outer edge
boss_xy = [[boss_c, boss_c], [outer_l - boss_c, boss_c],
           [boss_c, outer_w - boss_c], [outer_l - boss_c, outer_w - boss_c]];

// ---------------------------------------------------------------- helpers
module rounded_box(l, w, h, r) {
    hull() for (x = [r, l - r], y = [r, w - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

// Horizontal hole along +Y with a 45° point toward +Z so it prints without support.
module teardrop_y(d, len) {
    rotate([-90, 0, 0]) linear_extrude(len) union() {
        circle(d = d);
        rotate(225) square(d / 2);
    }
}

module engrave_text(t, size, depth = 0.6) {
    linear_extrude(depth + 0.01)
        text(t, size = size, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
}

module snowflake(r = 9, w = 1.4) {
    for (a = [0 : 60 : 120]) rotate(a) {
        square([2 * r, w], center = true);
        for (s = [-1, 1]) translate([s * r * 0.55, 0]) for (b = [-45, 45]) rotate(b) square([r * 0.55, w], center = true);
    }
}

// ---------------------------------------------------------------- box
module box() {
    difference() {
        union() {
            difference() {
                rounded_box(outer_l, outer_w, outer_h, corner_r);
                translate([wall, wall, floor_t])
                    rounded_box(inner_l, inner_w, inner_h + 1, max(corner_r - wall, 0.5));
            }
            // Lid screw bosses
            for (p = boss_xy) translate([p[0], p[1], 0]) cylinder(d = boss_d, h = outer_h);
            // Perfboard standoffs
            for (x = [pcb_hole_inset, pcb_l - pcb_hole_inset], y = [pcb_hole_inset, pcb_w - pcb_hole_inset])
                translate([wall + pcb_at[0] + x, wall + pcb_at[1] + y, 0]) cylinder(d = standoff_d, h = floor_t + standoff_h);
            // Buck converter bay
            translate([wall + buck_at[0] - bay_wall, wall + buck_at[1] - bay_wall, 0])
                difference() {
                    cube([buck_l + 2 * bay_wall, buck_w + 2 * bay_wall, floor_t + bay_h]);
                    translate([bay_wall, bay_wall, floor_t]) cube([buck_l, buck_w, bay_h + 1]);
                    // finger slot to lift the module out
                    translate([bay_wall + buck_l / 2 - 6, -1, floor_t + 1.5]) cube([12, buck_w + 2 * bay_wall + 2, bay_h]);
                }
            // Mounting ears on the left/right sides, flush with the back
            for (s = [0, 1]) translate([s ? outer_l : -ear_l, outer_w / 2 - ear_w / 2, 0])
                difference() {
                    hull() {
                        translate([s ? 0 : ear_l - 1, 0, 0]) cube([1, ear_w, ear_t]);
                        translate([s ? ear_l - ear_w / 4 : ear_w / 4, ear_w / 2, 0]) cylinder(d = ear_w * 0.6, h = ear_t);
                    }
                    translate([s ? ear_l * 0.55 : ear_l * 0.45, ear_w / 2, -1]) {
                        cylinder(d = ear_hole, h = ear_t + 2);
                        translate([0, 0, ear_t - 1.6]) cylinder(d1 = ear_hole, d2 = ear_hole + 4, h = 1.61);  // countersink
                    }
                }
        }
        // Insert holes
        for (p = boss_xy) translate([p[0], p[1], outer_h - insert_depth]) cylinder(d = insert_d, h = insert_depth + 1);
        // Standoff pilot holes
        for (x = [pcb_hole_inset, pcb_l - pcb_hole_inset], y = [pcb_hole_inset, pcb_w - pcb_hole_inset])
            translate([wall + pcb_at[0] + x, wall + pcb_at[1] + y, floor_t]) cylinder(d = standoff_hole, h = standoff_h + 1);
        // Connector holes + labels on the bottom (Y=0) wall
        n = len(connectors);
        x0 = outer_l / 2 - (n - 1) * conn_pitch / 2;
        for (i = [0 : n - 1]) {
            x = x0 + i * conn_pitch;
            translate([x, -1, conn_z]) teardrop_y(connectors[i][1], wall + 2);
            translate([x, 0.59, conn_z + connectors[i][1] / 2 + 6]) rotate([90, 0, 0]) engrave_text(connectors[i][0], 3.6);
        }
        // Weep hole at the lowest corner
        translate([wall + 6, -1, floor_t + weep_hole_d / 2 + 0.4]) rotate([-90, 0, 0]) cylinder(d = weep_hole_d, h = wall + 2, $fn = 24);
        // Back-face label
        translate([outer_l / 2, outer_w / 2, -0.01]) mirror([1, 0, 0]) engrave_text("TREE WATERING v3", 7);
    }
}

// ---------------------------------------------------------------- lid (modelled in assembled position)
module lid() {
    in_l = inner_l - 2 * fit;
    in_w = inner_w - 2 * fit;
    in_r = max(corner_r - wall - fit, 0.5);
    difference() {
        union() {
            translate([0, 0, outer_h]) rounded_box(outer_l, outer_w, lid_t, corner_r);
            // Locating lip
            translate([wall + fit, wall + fit, outer_h - lip_h])
                difference() {
                    rounded_box(in_l, in_w, lip_h + 0.01, in_r);
                    translate([lip_t, lip_t, -1]) rounded_box(in_l - 2 * lip_t, in_w - 2 * lip_t, lip_h + 2, max(in_r - lip_t, 0.5));
                }
            // Buzzer sleeve on the underside
            translate([buzzer_at[0] + wall, buzzer_at[1] + wall, outer_h - 5]) cylinder(d = buzzer_d + 3.2, h = 5.01);
        }
        // Clearance around the screw bosses
        for (p = boss_xy) translate([p[0], p[1], outer_h - lip_h - 1]) cylinder(d = boss_d + 2 * fit, h = lip_h + 1);
        // Screw holes with counterbore
        for (p = boss_xy) translate([p[0], p[1], outer_h - 1]) {
            cylinder(d = screw_clear, h = lid_t + 2);
            translate([0, 0, lid_t + 1 - screw_head_h]) cylinder(d = screw_head_d, h = screw_head_h + 1);
        }
        // Gasket groove over the wall
        translate([0, 0, outer_h - 0.01])
            linear_extrude(gasket_d + 0.01) gasket_ring_2d();
        // Panel holes
        translate([led_at[0] + wall, led_at[1] + wall, outer_h - 1]) cylinder(d = led_d, h = lid_t + 2);
        translate([button_at[0] + wall, button_at[1] + wall, outer_h - 1]) cylinder(d = button_d, h = lid_t + 2);
        // Buzzer pocket + grille
        translate([buzzer_at[0] + wall, buzzer_at[1] + wall, outer_h - 5.1]) cylinder(d = buzzer_d, h = 5.1 + lid_t - 1.2);
        for (a = [0 : 60 : 300]) translate([buzzer_at[0] + wall + 3.6 * cos(a), buzzer_at[1] + wall + 3.6 * sin(a), outer_h]) cylinder(d = 1.8, h = lid_t + 1, $fn = 16);
        translate([buzzer_at[0] + wall, buzzer_at[1] + wall, outer_h]) cylinder(d = 1.8, h = lid_t + 1, $fn = 16);
        // Front-panel engraving
        translate([0, 0, outer_h + lid_t - 0.6]) {
            translate([52, outer_w / 2 + 8]) engrave_text("TREE WATER", 10);
            translate([52, outer_w / 2 - 12]) linear_extrude(0.61) snowflake(10);
            translate([led_at[0] + wall, led_at[1] + wall + 7]) engrave_text("STATUS", 3.4);
            translate([button_at[0] + wall, button_at[1] + wall - 11]) engrave_text("TAP MUTE / HOLD RESET", 3.2);
        }
    }
}

module gasket_ring_2d(inset = 0) {
    // Centred on the wall: from wall/2 - w/2 to wall/2 + w/2
    o = wall / 2 + gasket_w / 2 - inset;
    i = wall / 2 - gasket_w / 2 + inset;
    difference() {
        translate([i, i]) offset(r = corner_r - i) square([outer_l - 2 * corner_r, outer_w - 2 * corner_r]);
        translate([o, o]) offset(r = max(corner_r - o, 0.1)) square([outer_l - 2 * corner_r - 2 * (o - i) + 2 * (o - i), outer_w - 2 * corner_r]);
    }
}

module gasket_2d() {
    // Ring that sits in the lid groove, 0.15 mm smaller per side for an easy fit.
    o = wall / 2 + gasket_w / 2 - 0.15;
    i = wall / 2 - gasket_w / 2 + 0.15;
    difference() {
        translate([i, i]) offset(r = corner_r - i) square([outer_l - 2 * i - 2 * (corner_r - i), outer_w - 2 * i - 2 * (corner_r - i)]);
        translate([o, o]) offset(r = max(corner_r - o, 0.1)) square([outer_l - 2 * o - 2 * (corner_r - o), outer_w - 2 * o - 2 * (corner_r - o)]);
    }
}

module gasket() {
    difference() {
        linear_extrude(gasket_d + 0.6) gasket_2d();
        // Holes at the screw bosses are not needed: the gasket runs outside them.
    }
}

// ---------------------------------------------------------------- tube clip
module tube_clip() {
    t = 2.4;
    w = 12;
    // Hook over the rim (profile in XZ, extruded along Y)
    rotate([90, 0, 0]) linear_extrude(w, center = true) difference() {
        union() {
            // inverted U over the rim
            translate([-t, -rim_drop]) square([rim_t + 2 * t, rim_drop + t]);
        }
        translate([0, -rim_drop - 1]) square([rim_t, rim_drop + 1]);
        // grip bump clearance
    }
    // Tube ring on the inside face of the stand, opening downward-facing for snap-in
    translate([-t - tube_od / 2 - 0.2, 0, -tube_od / 2 - 2])
        rotate([90, 0, 0]) linear_extrude(w, center = true) difference() {
            circle(d = tube_od + 2 * t);
            circle(d = tube_od);
            translate([-tube_od * 0.42, -tube_od]) square([tube_od * 0.84, tube_od]);  // snap opening at the bottom
        }
}

// ---------------------------------------------------------------- output
if (part == "box") box();
else if (part == "lid") translate([0, outer_w, outer_h + lid_t]) rotate([180, 0, 0]) lid();   // face down for printing
else if (part == "gasket") gasket();
else if (part == "tube_clip") rotate([-90, 0, 0]) tube_clip();
else if (part == "assembly") {
    color("#2e7d32") box();
    color("#c62828", 0.9) translate([0, 0, 25]) lid();
    color("#212121") translate([0, 0, outer_h + 12]) gasket();
    // Perfboard + ESP32 + buck placeholders
    color("#1b5e20") translate([wall + pcb_at[0], wall + pcb_at[1], floor_t + standoff_h]) cube([pcb_l, pcb_w, 1.6]);
    color("#263238") translate([wall + pcb_at[0] + 8, wall + pcb_at[1] + 11, floor_t + standoff_h + 10]) cube([55, 28, 1.6]);
    color("#1565c0") translate([wall + buck_at[0], wall + buck_at[1], floor_t + 0.5]) cube([buck_l - 1, buck_w - 1, 1.6]);
}
