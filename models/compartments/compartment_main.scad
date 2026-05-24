// ==========================================
// Main Control Compartment (Compartment 2)
// Hi3403 + GPS + IMU
// ==========================================
include <../config.scad>

module compartment_main() {
    bay_length = COMP_DIV_2 - COMP_DIV_1;
    bay_width = HULL_WIDTH * 0.5;
    bay_height = HULL_HEIGHT * 0.6;

    difference() {
        cube([bay_width - 6, bay_length - 6, bay_height], center=true);

        // Hi3403 board cavity
        translate([0, 0, 5])
            cube([BOARD_LENGTH + BOARD_CLEARANCE,
                  BOARD_WIDTH + BOARD_CLEARANCE,
                  BOARD_HEIGHT + BOARD_CLEARANCE], center=true);

        // M3 mounting posts for board
        for (x = [-BOARD_LENGTH/2 + 5, BOARD_LENGTH/2 - 5])
            for (y = [-BOARD_WIDTH/2 + 5, BOARD_WIDTH/2 - 5])
                translate([x, y, -bay_height/2 + 2])
                    cylinder(r=3, h=8, $fn=12);

        // Cable routing channels
        translate([bay_width/2 - 5, 0, -5])
            cube([6, bay_length - 20, 10], center=true);

        // GPS antenna pass-through
        translate([0, bay_length/2 - 10, bay_height/2 - 5])
            cylinder(r=5, h=12, $fn=16);
    }

    // O-ring groove for lid seal
    translate([0, 0, bay_height/2 - 1])
        linear_extrude(height=2)
        offset(delta=-O_RING_GROOVE_DEPTH)
        square([bay_width - 10, bay_length - 10], center=true);
}

compartment_main();
