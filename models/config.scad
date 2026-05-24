// ==========================================
// AQUA-X1 Vessel Configuration Parameters
// ==========================================

// --- Overall hull dimensions ---
HULL_LENGTH = 600;        // mm (total length)
HULL_WIDTH = 280;         // mm (beam)
HULL_HEIGHT = 120;        // mm (draft + freeboard)
HULL_WALL = 3;            // mm (minimum wall, 4 layers @ 0.75mm)

// --- 3D printing parameters ---
LAYER_HEIGHT = 0.2;       // mm
NOZZLE = 0.4;             // mm
WALL_LINES = 4;           // minimum outer walls
TOP_BOTTOM_LAYERS = 6;    // top/bottom solid layers
INFILL_DENSITY = 0.20;    // 20% for hull, 100% for structural

// --- Compartment divider positions (mm from bow) ---
COMP_DIV_1 = 120;  // Between weight compartment and main
COMP_DIV_2 = 200;  // Between main and battery
COMP_DIV_3 = 350;  // Between battery and comm
COMP_DIV_4 = 430;  // Between comm and motor

// --- Thruster configuration ---
THRUSTER_ANGLE_DEG = 30;  // Rear thruster offset angle
T1_X = 100;               // Front thruster position from bow
T2_X = 480;               // Rear-left thruster position from bow
T3_X = 480;               // Rear-right thruster position from bow
T2_Y = -60;               // Rear-left offset from centerline
T3_Y = 60;                // Rear-right offset from centerline

// --- Magnetic coupling ---
MAG_COUPLING_INNER_RADIUS = 15;  // mm (inner magnet circle)
MAG_COUPLING_OUTER_RADIUS = 18;  // mm (outer magnet circle)
MAG_COUPLING_HEIGHT = 10;        // mm
HULL_PENETRATION_THICKNESS = 4;  // mm (wall thickness at coupling point)

// --- O-ring seal ---
O_RING_CROSS_SECTION = 2.62;  // mm (AS568 standard)
O_RING_GROOVE_DEPTH = 2.0;    // mm (76% compression)
O_RING_GROOVE_WIDTH = 3.5;    // mm
O_RING_SQUEEZE = 0.62;        // mm (24% squeeze)

// --- Battery compartment ---
BATTERY_LENGTH = 150;  // mm (4S2P 21700 pack)
BATTERY_WIDTH = 80;    // mm
BATTERY_HEIGHT = 45;   // mm
BATTERY_CLEARANCE = 5; // mm (EVA foam + wires)

// --- Hi3403 board dimensions ---
BOARD_LENGTH = 100;  // mm (typical dev board)
BOARD_WIDTH = 70;    // mm
BOARD_HEIGHT = 25;   // mm (with heatsink)
BOARD_CLEARANCE = 5; // mm

// --- Camera mount ---
CAMERA_BASELINE = 120;  // mm (stereo baseline)
CAMERA_TILT_ANGLE = -5; // degrees (slight downward angle)

// --- Tolerances ---
PRESS_FIT_CLEARANCE = 0.2;  // mm (for snug fits)
SCREW_CLEARANCE = 0.4;      // mm (for M3 screws)
THREAD_TOLERANCE = 0.15;    // mm (for tap holes)

// --- Helper functions ---
function mm_to_cells(mm) = mm / LAYER_HEIGHT;
function wall_thickness() = WALL_LINES * NOZZLE;
