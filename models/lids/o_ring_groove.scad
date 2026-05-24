// ==========================================
// O-Ring Groove Generator
// Creates a groove profile for AS568 standard O-rings
// ==========================================
include <../config.scad>

// --- Lid with O-ring groove ---
module sealed_lid(width, length, height=12) {
    difference() {
        // Main lid body
        translate([0, 0, height/2])
            cube([width, length, height], center=true);

        // O-ring groove
        translate([0, 0, 1])
            linear_extrude(height=3)
            offset(delta=-O_RING_GROOVE_DEPTH)
            square([width - O_RING_CROSS_SECTION*2,
                    length - O_RING_CROSS_SECTION*2], center=true);

        // Screw holes (4 corners) - M3 clearance
        hole_offset_x = width/2 - 10;
        hole_offset_y = length/2 - 10;
        for (hx = [-hole_offset_x, hole_offset_x])
            for (hy = [-hole_offset_y, hole_offset_y])
                translate([hx, hy, -1])
                    cylinder(r=1.7 + SCREW_CLEARANCE, h=height+2, $fn=16);
    }
}
