// ==========================================
// Propeller Shaft (external, in water)
// Connects to outer magnetic rotor
// ==========================================
include <../config.scad>

module prop_shaft(length=30) {
    difference() {
        // Main shaft
        cylinder(r=3, h=length, $fn=16);

        // Keyway groove
        translate([2.5, 0, -1])
            cube([2, 2, length + 2], center=true);
    }

    // Propeller hub
    translate([0, 0, length])
        cylinder(r=8, h=6, $fn=24);

    // M5 threaded hole for propeller nut
    translate([0, 0, length + 6])
        cylinder(r=2.5, h=5, $fn=12);
}

prop_shaft();
