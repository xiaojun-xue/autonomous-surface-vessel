// ==========================================
// Flexible Solar Panel Retention Clips
// Holds 20W ETFE panel to hull deck
// ==========================================
include <../config.scad>

module solar_panel_clip() {
    clip_height = 8;

    // Base plate (adhesive to hull)
    cube([30, 15, 3], center=true);

    // Spring clip arm
    difference() {
        union() {
            // Vertical arm
            translate([-12, 0, clip_height/2 + 1.5])
                cube([4, 12, clip_height], center=true);
            // Horizontal grip
            translate([-12, 0, clip_height + 1.5])
                cube([15, 10, 3], center=true);
        }

        // Clearance for panel edge
        translate([-5, 0, clip_height + 1.5])
            cube([16, 8, 4], center=true);
    }
}

// 4 clips around panel perimeter
for (x = [-200, 200])
    for (y = [-80, 80])
        translate([x, y, 0])
            solar_panel_clip();
