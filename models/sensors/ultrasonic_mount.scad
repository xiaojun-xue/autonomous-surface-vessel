// ==========================================
// Waterproof Ultrasonic Sensor Mount
// JSN-SR04T with IP68 seal
// ==========================================
include <../config.scad>

module ultrasonic_mount() {
    sensor_diameter = 24;  // JSN-SR04T transducer diameter

    difference() {
        // Mount body
        cylinder(r=sensor_diameter/2 + 5, h=20, $fn=32);

        // Sensor hole
        translate([0, 0, 5])
            cylinder(r=sensor_diameter/2 + PRESS_FIT_CLEARANCE, h=16, $fn=24);

        // Wire channel
        translate([0, -15, -5])
            cube([4, 10, 12], center=true);
    }

    // Seal ring
    translate([0, 0, 2])
        difference() {
            cylinder(r=sensor_diameter/2 + 3, h=3, $fn=24);
            cylinder(r=sensor_diameter/2 + 1, h=4, $fn=24);
        }
}

ultrasonic_mount();
