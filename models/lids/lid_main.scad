// ==========================================
// Main Compartment Lid
// O-ring sealed, 4x M3 screws
// ==========================================
include <../config.scad>
include <o_ring_groove.scad>

// Lid for the main control compartment
module main_compartment_lid() {
    width = HULL_WIDTH * 0.5 - 10;
    length = COMP_DIV_2 - COMP_DIV_1 - 6;
    sealed_lid(width, length);

    // GPS antenna pass-through hole
    translate([0, length/2 - 8, 0])
        cylinder(r=5 + PRESS_FIT_CLEARANCE, h=14, $fn=16);
}

main_compartment_lid();
