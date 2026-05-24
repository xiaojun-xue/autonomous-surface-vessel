/**
 * Emergency stop — requires confirmation, sends immediate halt command.
 */
window.initEmergency = function() {
    const btn = document.getElementById('emergencyBtn');
    const overlay = document.getElementById('emergencyOverlay');
    const disarmBtn = document.getElementById('disarmBtn');
    let emergencyActive = false;
    let disarmHoldTimer = null;

    btn.addEventListener('click', () => {
        if (emergencyActive) return;
        activateEmergency();
    });

    // Long press to activate (500ms)
    let pressTimer = null;
    btn.addEventListener('mousedown', () => {
        pressTimer = setTimeout(() => {
            activateEmergency();
        }, 500);
    });
    btn.addEventListener('mouseup', () => clearTimeout(pressTimer));
    btn.addEventListener('mouseleave', () => clearTimeout(pressTimer));

    // Keyboard shortcut: Ctrl+Shift+E
    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.shiftKey && e.key === 'E') {
            e.preventDefault();
            if (!emergencyActive) activateEmergency();
            else if (emergencyActive) disarmEmergency();
        }
    });

    function activateEmergency() {
        emergencyActive = true;
        overlay.style.display = 'flex';
        btn.disabled = true;

        // Send emergency command
        app.sendCommand('emergency');

        console.warn('EMERGENCY STOP ACTIVATED');
    }

    // Disarm: hold button for 2 seconds
    disarmBtn.addEventListener('mousedown', () => {
        disarmHoldTimer = setTimeout(() => {
            disarmEmergency();
        }, 2000);
    });
    disarmBtn.addEventListener('mouseup', () => clearTimeout(disarmHoldTimer));
    disarmBtn.addEventListener('mouseleave', () => clearTimeout(disarmHoldTimer));

    function disarmEmergency() {
        emergencyActive = false;
        overlay.style.display = 'none';
        btn.disabled = false;
        console.log('Emergency disarmed');
    }
};
