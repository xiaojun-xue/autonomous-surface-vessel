// ==========================================
// Lifting/Transport Handle
// ==========================================
include <../config.scad>

module lifting_eye() {
    // Mount base
    difference() {
        cube([30, 20, 5], center=true);

        // Mounting holes (2x M4)
        for (x = [-10, 10])
            translate([x, 0, -3])
                cylinder(r=2.2 + SCREW_CLEARANCE, h=8, $fn=12);
    }

    // Eye loop
    difference() {
        translate([0, 0, 8])
            torus(r1=12, r2=3, $fn=32);

        // Inner hole (already hollow from torus, this is just for clarity)
    }
}

// 2x lifting eyes (front and rear)
translate([0, -HULL_LENGTH/2 + 30, 0]) lifting_eye();
translate([0, HULL_LENGTH/2 - 30, 0]) lifting_eye();
