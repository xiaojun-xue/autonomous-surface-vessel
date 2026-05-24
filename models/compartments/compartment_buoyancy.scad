// ==========================================
// Buoyancy/Weight Compartment (Compartment 1)
//铅块/铁砂配重 - no sealing needed
// ==========================================
include <../config.scad>

module compartment_buoyancy() {
    bay_length = COMP_DIV_1;
    bay_width = HULL_WIDTH * 0.4;

    // Weight tray with drainage holes
    difference() {
        cube([bay_width - 6, bay_length - 6, HULL_HEIGHT * 0.4], center=true);
        // Lead weight cavity
        cube([bay_width - 12, bay_length - 12, HULL_HEIGHT * 0.4 - 4], center=true);
        // Drainage holes
        for (x = [-15, 0, 15])
            for (y = [-20, 0, 20])
                translate([x, y, -HULL_HEIGHT * 0.2])
                    cylinder(r=4, h=20, $fn=12);
    }

    // Internal ribs for weight distribution
    for (y = [-30, 0, 30])
        translate([0, y, -HULL_HEIGHT * 0.15])
            cube([bay_width - 10, 3, 3], center=true);
}

compartment_buoyancy();
