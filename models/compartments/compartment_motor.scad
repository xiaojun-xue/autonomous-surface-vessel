// ==========================================
// Motor/ESC Compartment (Compartment 5)
// STM32 + 3x ESCs + heat dissipation fins
// ==========================================
include <../config.scad>

module compartment_motor() {
    bay_length = HULL_LENGTH - COMP_DIV_4;
    bay_width = HULL_WIDTH * 0.5;
    bay_height = HULL_HEIGHT * 0.5;

    difference() {
        cube([bay_width - 6, bay_length - 6, bay_height], center=true);

        // Internal cavity
        cube([bay_width - 12, bay_length - 12, bay_height - 4], center=true);

        // ESC mounting slots (3 positions)
        for (i = [0, 1, 2]) {
            translate([0, -20 + i * 20, bay_height/2 - 3])
                cube([30, 8, 4], center=true);
        }

        // STM32 mounting position
        translate([bay_width/2 - 15, 0, 3])
            cube([25, 20, 2], center=true);

        // Heat sink fin slots (exterior)
        for (f = [-20, -10, 0, 10, 20]) {
            translate([bay_width/2 + 1, f, 0])
                cube([8, 3, bay_height], center=true);
        }
    }

    // Waterproof connector mounts (GX16)
    for (y = [-30, 0, 30]) {
        translate([bay_width/2 - 3, y, -5])
            cylinder(r=8, h=10, $fn=24);
    }

    // O-ring groove
    translate([0, 0, bay_height/2 - 1])
        linear_extrude(height=2)
        offset(delta=-O_RING_GROOVE_DEPTH)
        square([bay_width - 10, bay_length - 10], center=true);
}

compartment_motor();
