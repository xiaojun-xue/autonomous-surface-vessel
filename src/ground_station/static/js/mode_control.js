/**
 * Operating mode control buttons with client-side transition rules.
 */
window.initModeControl = function() {
    const MODE_TRANSITIONS = {
        0: [1, 3],       // MANUAL -> AUTO, HOLD
        1: [0, 2, 3],    // AUTO -> MANUAL, RTL, HOLD
        2: [0, 3],       // RTL -> MANUAL, HOLD
        3: [0, 1, 2],    // HOLD -> MANUAL, AUTO, RTL
    };
    const MODE_NAMES = ['MANUAL', 'AUTO', 'RTL', 'HOLD'];

    const buttons = document.querySelectorAll('.mode-btn');
    let currentMode = 3; // Default HOLD

    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetMode = parseInt(btn.dataset.mode);

            // Validate transition
            if (!MODE_TRANSITIONS[currentMode].includes(targetMode)) {
                console.warn(`Invalid mode transition: ${MODE_NAMES[currentMode]} -> ${MODE_NAMES[targetMode]}`);
                return;
            }

            // Confirm AUTO
            if (targetMode === 1 && !confirm('Start autonomous mission?')) {
                return;
            }

            app.sendCommand('mode', { mode: targetMode });
        });
    });

    app.registerModule({
        onMessage(data) {
            if (data.type === 'telemetry' && data.mode !== undefined) {
                currentMode = data.mode;
                updateButtons(currentMode);
            }
        }
    });

    function updateButtons(mode) {
        buttons.forEach(btn => {
            const m = parseInt(btn.dataset.mode);
            btn.classList.toggle('active', m === mode);
            btn.disabled = !MODE_TRANSITIONS[mode].includes(m) && m !== mode;
        });
    }
};
