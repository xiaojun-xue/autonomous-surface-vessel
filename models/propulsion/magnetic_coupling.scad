// ==========================================
// Magnetic Coupling for Waterproof Thruster
// Inner rotor (inside hull) drives outer rotor (in water)
// through the hull wall using NdFeB magnets
// ==========================================
include <../config.scad>

// --- Inner rotor (motor side, inside dry hull) ---
module inner_rotor() {
    difference() {
        cylinder(r=MAG_COUPLING_OUTER_RADIUS, h=MAG_COUPLING_HEIGHT, $fn=32);

        // Motor shaft hole (6mm for 5006 motor)
        translate([0, 0, -1]) cylinder(r=3, h=MAG_COUPLING_HEIGHT + 2, $fn=16);

        // Magnet pockets (4x, alternating N/S)
        for (i = [0:3]) {
            angle = i * 90;
            rotate([0, 0, angle])
                translate([MAG_COUPLING_INNER_RADIUS + 1.5, 0, 1])
                cylinder(r=4, h=MAG_COUPLING_HEIGHT - 2, $fn=16);
        }
    }

    // Keyway for motor shaft
    cube([3, 8, MAG_COUPLING_HEIGHT], center=true);
}

// --- Outer rotor (propeller side, in water) ---
module outer_rotor() {
    difference() {
        cylinder(r=MAG_COUPLING_OUTER_RADIUS, h=MAG_COUPLING_HEIGHT, $fn=32);

        // Propeller shaft hole (6mm)
        translate([0, 0, -1]) cylinder(r=3, h=MAG_COUPLING_HEIGHT + 2, $fn=16);

        // Magnet pockets (mirrored from inner)
        for (i = [0:3]) {
            angle = i * 90 + 45;  // Offset for attraction
            rotate([0, 0, angle])
                translate([MAG_COUPLING_INNER_RADIUS + 1.5, 0, 1])
                cylinder(r=4, h=MAG_COUPLING_HEIGHT - 2, $fn=16);
        }
    }

    // Propeller mount (M5 threaded)
    translate([0, 0, MAG_COUPLING_HEIGHT/2])
        cylinder(r=8, h=5, $fn=24);
}

// --- Hull wall spacer ---
module hull_wall_coupling() {
    difference() {
        cylinder(r=MAG_COUPLING_OUTER_RADIUS + 2, h=HULL_PENETRATION_THICKNESS, $fn=32);
        cylinder(r=MAG_COUPLING_INNER_RADIUS - 2, h=HULL_PENETRATION_THICKNESS + 1, $fn=32);
    }
}

// --- Full assembly ---
module magnetic_coupling_assembly() {
    hull_wall_coupling();
    translate([0, 0, -MAG_COUPLING_HEIGHT]) inner_rotor();
    translate([0, 0, HULL_PENETRATION_THICKNESS]) outer_rotor();
}

magnetic_coupling_assembly();
