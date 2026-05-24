// ==========================================
// IP68 Cable Gland for Sensor Wiring
// Replaces GX16 connector for simpler wire pass-through
// ==========================================
include <../config.scad>

module cable_gland(num_wires=3, wire_diameter=2) {
    outer_r = 12;
    body_h = 20;

    // Main body
    difference() {
        cylinder(r=outer_r, h=body_h, $fn=32);

        // Wire holes
        for (i = [0:num_wires-1]) {
            angle = i * 360 / num_wires;
            rotate([0, 0, angle])
                translate([4, 0, -1])
                cylinder(r=wire_diameter/2 + 0.3, h=body_h + 2, $fn=8);
        }

        // Thread for nut (simplified hex pattern)
        cylinder(r=outer_r - 2, h=8, $fn=6);
    }

    // Compression ring
    translate([0, 0, body_h - 3])
        cylinder(r=outer_r - 1, h=3, $fn=32);
}

cable_gland();
