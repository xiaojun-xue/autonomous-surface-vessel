// ==========================================
// ToF Sensor Mount
// VL53L1X angled mount (3 positions)
// ==========================================
include <../config.scad>

module tof_mount(angle=0) {
    sensor_width = 13;
    sensor_height = 6;

    rotate([0, 0, angle]) {
        // Mount base
        cube([sensor_width + 6, sensor_height + 6, 8], center=true);

        // Sensor cutout
        translate([0, 0, 2])
            cube([sensor_width + 2, sensor_height + 2, 6], center=true);

        // IR window
        translate([0, sensor_height/2 + 3, 0])
            cylinder(r=4, h=4, $fn=12);

        // Mounting tabs
        for (x = [-1, 1])
            translate([x * (sensor_width/2 + 3), 0, -4])
                cylinder(r=2, h=3, $fn=12);
    }
}

// 3 mounts: front, left, right
to_front = translate([0, 0, 0]) tof_mount(0);
to_left = translate([0, 0, 0]) tof_mount(45);
to_right = translate([0, 0, 0]) tof_mount(-45);
