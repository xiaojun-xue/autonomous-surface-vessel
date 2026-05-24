// ==========================================
// Communication Compartment (Compartment 4)
// 4G module + WiFi antenna
// ==========================================
include <../config.scad>

module compartment_comm() {
    bay_length = COMP_DIV_4 - COMP_DIV_3;
    bay_width = HULL_WIDTH * 0.45;
    bay_height = HULL_HEIGHT * 0.5;

    difference() {
        cube([bay_width - 6, bay_length - 6, bay_height], center=true);

        // 4G module cavity
        cube([60, 40, 20], center=true);

        // SMA antenna bulkhead holes
        translate([0, bay_length/2 - 8, bay_height/2 - 5])
            cylinder(r=4, h=12, $fn=16);

        // Cable routing
        translate([bay_width/2 - 5, 0, -3])
            cube([6, bay_length - 16, 8], center=true);
    }

    // O-ring groove
    translate([0, 0, bay_height/2 - 1])
        linear_extrude(height=2)
        offset(delta=-O_RING_GROOVE_DEPTH)
        square([bay_width - 10, bay_length - 10], center=true);
}

compartment_comm();
