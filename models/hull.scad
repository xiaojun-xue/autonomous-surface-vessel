// ==========================================
// AQUA-X1 Main Hull Body
// Streamlined catamaran-style with 5 compartments
// ==========================================
include <config.scad>

// --- Hull profile cross-section ---
module hull_cross_section(width, height, draft_ratio=0.5) {
    draft_h = height * draft_ratio;
    freeboard_h = height - draft_h;
    w2 = width / 2;

    polygon(points=[
        [0, 0],
        [-w2*0.4, -draft_h*0.3],
        [-w2, -draft_h],
        [-w2, freeboard_h],
        [-w2*0.6, freeboard_h + 3],
        [0, freeboard_h + 5],
        [w2*0.6, freeboard_h + 3],
        [w2, freeboard_h],
        [w2, -draft_h],
        [w2*0.4, -draft_h*0.3],
    ]);
}

// --- Main hull shell (hollow) ---
module hull_shell() {
    difference() {
        linear_extrude(height=HULL_LENGTH, center=true, twist=0)
            hull_cross_section(HULL_WIDTH, HULL_HEIGHT);

        translate([0, 0, 0])
            linear_extrude(height=HULL_LENGTH + 2, center=true)
            hull_cross_section(
                HULL_WIDTH - wall_thickness()*2,
                HULL_HEIGHT - wall_thickness()
            );
    }
}

// --- Compartment dividers ---
module compartment_divider(x_pos) {
    translate([0, -HULL_LENGTH/2 + x_pos, 0])
        rotate([90, 0, 0])
        hull_cross_section(
            HULL_WIDTH - wall_thickness()*2 - 2,
            HULL_HEIGHT - wall_thickness() - 1
        );
}

// --- Complete hull with dividers ---
module complete_hull() {
    difference() {
        hull_shell();
        translate([-HULL_WIDTH/2 - 10, -HULL_LENGTH/2 - 5, HULL_HEIGHT * 0.5])
            cube([HULL_WIDTH + 20, HULL_LENGTH + 10, 20]);
    }

    translate([0, 0, HULL_HEIGHT * 0.5 - 2])
        compartment_divider(COMP_DIV_1);
    compartment_divider(COMP_DIV_2);
    compartment_divider(COMP_DIV_3);
    compartment_divider(COMP_DIV_4);
}

// --- Thruster mount housings ---
module thruster_housing(x_pos, y_offset, angle=0) {
    translate([y_offset, -HULL_LENGTH/2 + x_pos, -HULL_HEIGHT * 0.3])
        rotate([0, 0, angle])
        cylinder(r=22, h=30, center=true, $fn=32);
}

// --- Assemble complete model ---
module aqua_x1_hull() {
    complete_hull();
    thruster_housing(T1_X, 0, 0);
    thruster_housing(T2_X, T2_Y, THRUSTER_ANGLE_DEG);
    thruster_housing(T3_X, T3_Y, -THRUSTER_ANGLE_DEG);
}

aqua_x1_hull();
