// ==========================================
// 4G/WiFi Antenna SMA Bulkhead Mount
// ==========================================
include <../config.scad>

module antenna_mount() {
    // Bulkhead body
    difference() {
        cylinder(r=8, h=20, $fn=24);

        // SMA connector hole
        translate([0, 0, 5])
            cylinder(r=4, h=12, $fn=16);

        // Wrench flats (hex)
        cylinder(r=7, h=8, $fn=6);
    }

    // Mounting nut (outside hull)
    translate([0, 0, -5])
        cylinder(r=6, h=5, $fn=6);

    // Waterproof washer
    translate([0, 0, 8])
        difference() {
            cylinder(r=12, h=3, $fn=24);
            cylinder(r=5, h=4, $fn=16);
        }
}

antenna_mount();
