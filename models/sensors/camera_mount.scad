// ==========================================
// Stereo Camera Forward Mount
// Holds two OV9281 cameras with 120mm baseline
// Angled slightly downward (-5 degrees)
// ==========================================
include <../config.scad>

module camera_mount() {
    camera_width = 38;
    camera_height = 38;
    camera_depth = 30;

    plate_width = CAMERA_BASELINE + camera_width + 20;

    // Main mounting plate
    difference() {
        cube([plate_width, 50, 8], center=true);

        // Cutouts for cameras
        translate([-CAMERA_BASELINE/2, 0, 2])
            cube([camera_width + 4, camera_depth + 4, 10], center=true);
        translate([CAMERA_BASELINE/2, 0, 2])
            cube([camera_width + 4, camera_depth + 4, 10], center=true);

        // Lens holes
        translate([-CAMERA_BASELINE/2, 5, -2])
            cylinder(r=8, h=6, $fn=24);
        translate([CAMERA_BASELINE/2, 5, -2])
            cylinder(r=8, h=6, $fn=24);
    }

    // Camera brackets
    for (x = [-CAMERA_BASELINE/2, CAMERA_BASELINE/2]) {
        translate([x, -20, -2]) {
            cube([camera_width + 4, 4, 25]);
            cube([4, camera_depth + 4, 25]);
            cube([camera_width, 4, 25]);
        }
    }

    // Hull attachment points
    for (x = [-plate_width/2 + 10, plate_width/2 - 10]) {
        translate([x, 0, -6])
            cylinder(r=2, h=12, $fn=12);
    }
}

camera_mount();
