// ==========================================
// GPS Antenna Mount
// Mounts on top of hull, weatherproof
// ==========================================
include <../config.scad>

module gps_mount() {
    // Base plate
    cube([50, 50, 4], center=true);

    // Antenna dome clearance
    translate([0, 0, 4])
        difference() {
            cylinder(r=20, h=15, $fn=32);
            cylinder(r=18, h=16, $fn=32);
        }

    // Mounting holes (4x M3)
    for (x = [-20, 20])
        for (y = [-20, 20])
            translate([x, y, -2])
                cylinder(r=1.7 + SCREW_CLEARANCE, h=8, $fn=12);

    // Cable routing groove
    translate([0, 22, 0])
        cube([6, 8, 6], center=true);
}

gps_mount();
