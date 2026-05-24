/**
 * Virtual joystick for manual thruster control.
 * Uses NippleJS for touch/mouse input, inverse kinematics for 3-thruster layout.
 */
window.initJoystick = function() {
    const zone = document.getElementById('joystickZone');
    if (!zone || typeof nipplejs === 'undefined') {
        console.warn('Joystick zone or NippleJS not available');
        return;
    }

    const joystick = nipplejs.create({
        zone: zone,
        mode: 'static',
        position: { left: '50%', top: '50%' },
        color: '#3498db',
        size: 140,
    });

    let sendInterval = null;
    let lastThrust = { t1: 0, t2: 0, t3: 0 };

    joystick.on('move', (evt, data) => {
        if (!data.vector) return;
        const jy = -data.vector.y;  // Up = forward
        const jx = data.vector.x;   // Right = right

        // Inverse kinematics for triangular thruster layout
        // T1 (front): jy
        // T2 (rear-left): -jy*0.5 - jx*0.866
        // T3 (rear-right): -jy*0.5 + jx*0.866
        const t1 = clamp(jy, -1, 1);
        const t2 = clamp(-jy * 0.5 - jx * 0.866, -1, 1);
        const t3 = clamp(-jy * 0.5 + jx * 0.866, -1, 1);

        lastThrust = { t1, t2, t3 };
    });

    joystick.on('end', () => {
        lastThrust = { t1: 0, t2: 0, t3: 0 };
    });

    // Send at 10Hz
    sendInterval = setInterval(() => {
        if (!app.connected) return;
        const { t1, t2, t3 } = lastThrust;
        if (t1 === 0 && t2 === 0 && t3 === 0) return;

        app.sendCommand('motor', {
            commands: [
                { thruster_id: 1, thrust_ratio: t1 },
                { thruster_id: 2, thrust_ratio: t2 },
                { thruster_id: 3, thrust_ratio: t3 },
            ]
        });
    }, 100);

    function clamp(val, min, max) {
        return Math.max(min, Math.min(max, val));
    }
};
