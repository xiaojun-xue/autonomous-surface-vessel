// ==========================================
// Battery Compartment (Compartment 3)
// 4S2P 21700 pack + BMS + EVA foam buffer
// ==========================================
include <../config.scad>

module compartment_battery() {
    bay_length = COMP_DIV_3 - COMP_DIV_2;
    bay_width = HULL_WIDTH * 0.5;
    bay_height = HULL_HEIGHT * 0.6;

    difference() {
        cube([bay_width - 6, bay_length - 6, bay_height], center=true);

        // Battery cavity
        cube([
            BATTERY_LENGTH + BATTERY_CLEARANCE,
            BATTERY_WIDTH + BATTERY_CLEARANCE,
            BATTERY_HEIGHT + BATTERY_CLEARANCE
        ], center=true);

        // Ventilation holes (small, top only)
        for (x = [-20, 0, 20])
            translate([x, 0, bay_height/2 - 2])
                cylinder(r=3, h=10, $fn=12);

        // BMS mounting recess
        translate([bay_width/2 - 15, 0, bay_height/2 - 3])
            cube([25, 30, 4], center=true);
    }

    // EVA foam buffer
    translate([0, 0, -bay_height/2 + 2])
        cube([BATTERY_WIDTH + 2, BATTERY_LENGTH + 2, 2], center=true);

    // O-ring groove
    translate([0, 0, bay_height/2 - 1])
        linear_extrude(height=2)
        offset(delta=-O_RING_GROOVE_DEPTH)
        square([bay_width - 10, bay_length - 10], center=true);
}

compartment_battery();
