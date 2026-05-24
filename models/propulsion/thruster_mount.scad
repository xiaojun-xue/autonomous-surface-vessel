// ==========================================
// Thruster Motor Housing Mount
// Attaches to hull and holds motor in dry compartment
// ==========================================
include <../config.scad>

module thruster_mount(angle=0) {
    motor_radius = 14;  // 5006 motor outer diameter ~28mm
    mount_height = 40;

    rotate([0, 0, angle]) {
        // Main motor tube
        difference() {
            cylinder(r=motor_radius + 4, h=mount_height, $fn=32);
            cylinder(r=motor_radius + 1, h=mount_height + 2, $fn=32);
        }

        // Mounting flange (attaches to hull)
        translate([0, 0, -5])
            cylinder(r=20, h=10, $fn=32);

        // Mounting screw holes (4x M3)
        for (i = [0:3]) {
            rotate([0, 0, i * 90])
                translate([16, 0, -2])
                cylinder(r=1.7 + SCREW_CLEARANCE, h=12, $fn=12);
        }

        // Wire exit channel
        translate([0, motor_radius + 2, mount_height/2])
            cube([6, 8, mount_height], center=true);
    }
}

thruster_mount();
