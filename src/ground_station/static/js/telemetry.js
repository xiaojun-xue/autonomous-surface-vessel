/**
 * Telemetry dashboard module — updates DOM elements with live data.
 */
window.initTelemetry = function() {
    const els = {
        gps: document.getElementById('gpsCoords'),
        speed: document.getElementById('speed'),
        heading: document.getElementById('heading'),
        batteryFill: document.getElementById('batteryFill'),
        batteryPercent: document.getElementById('batteryPercent'),
        batteryVoltage: document.getElementById('batteryVoltage'),
        batteryCurrent: document.getElementById('batteryCurrent'),
        solar: document.getElementById('solarVoltage'),
        motorT1: document.getElementById('motorT1'),
        motorT2: document.getElementById('motorT2'),
        motorT3: document.getElementById('motorT3'),
        motorT1Val: document.getElementById('motorT1Val'),
        motorT2Val: document.getElementById('motorT2Val'),
        motorT3Val: document.getElementById('motorT3Val'),
        statusHealthy: document.getElementById('statusHealthy'),
        statusLeakFront: document.getElementById('statusLeakFront'),
        statusLeakRear: document.getElementById('statusLeakRear'),
        tempValue: document.getElementById('tempValue'),
        errorMessage: document.getElementById('errorMessage'),
        modeBadge: document.getElementById('modeBadge'),
    };

    const MODE_NAMES = ['MANUAL', 'AUTO', 'RTL', 'HOLD'];
    let lastTelemetryTime = 0;

    app.registerModule({
        onMessage(data) {
            if (data.type === 'telemetry') {
                updateTelemetry(data);
                lastTelemetryTime = Date.now();
            } else if (data.type === 'status') {
                updateStatus(data);
            }
        }
    });

    function updateTelemetry(data) {
        // GPS
        els.gps.textContent = `${data.latitude?.toFixed(4) || '--'}, ${data.longitude?.toFixed(4) || '--'}`;

        // Speed
        const speedKnots = data.speed_knots || (data.speed_over_ground || 0) * 1.944;
        els.speed.textContent = `${(data.speed_over_ground || 0).toFixed(1)} m/s (${speedKnots.toFixed(1)} kt)`;

        // Heading
        const cardinal = data.heading_cardinal || headingToCardinal(data.heading || 0);
        els.heading.textContent = `${(data.heading || 0).toFixed(0)}° ${cardinal}`;

        // Battery
        const bp = data.battery_percent || 0;
        els.batteryFill.style.width = `${bp}%`;
        els.batteryFill.className = 'battery-fill' +
            (bp < 10 ? ' critical' : bp < 30 ? ' warning' : '');
        els.batteryPercent.textContent = `${bp}%`;
        els.batteryVoltage.textContent = data.battery_voltage ? `${data.battery_voltage.toFixed(1)}V` : '--V';
        els.batteryCurrent.textContent = data.battery_current ? `${data.battery_current.toFixed(1)}A` : '--A';

        // Solar
        els.solar.textContent = data.solar_voltage ? `${data.solar_voltage.toFixed(1)}V` : '--V';

        // Motors
        const rpms = data.motor_rpm || [0, 0, 0];
        const maxRpm = 10000;
        for (let i = 1; i <= 3; i++) {
            const rpm = rpms[i - 1] || 0;
            const pct = Math.min(Math.abs(rpm) / maxRpm * 100, 100);
            els[`motorT${i}`].style.width = `${pct}%`;
            els[`motorT${i}Val`].textContent = `${rpm.toFixed(0)} RPM`;
        }

        // Mode badge
        const mode = data.mode ?? 3;
        els.modeBadge.textContent = MODE_NAMES[mode] || 'UNKNOWN';
    }

    function updateStatus(data) {
        // System health
        const sysIcon = els.statusHealthy.querySelector('.status-icon');
        sysIcon.className = 'status-icon ' + (data.system_healthy ? 'healthy' : 'error');

        // Leak indicators
        setLeakStatus(els.statusLeakFront, data.water_leak_front);
        setLeakStatus(els.statusLeakRear, data.water_leak_rear);

        // Temperature
        els.tempValue.textContent = data.internal_temp ? `${data.internal_temp.toFixed(1)}°C` : '--°C';
        const tempIcon = els.statusTemp.querySelector('.status-icon');
        tempIcon.className = 'status-icon' +
            ((data.internal_temp || 0) > 60 ? ' error' : (data.internal_temp || 0) > 45 ? ' warning' : ' healthy');

        // Error message
        if (data.error_message) {
            els.errorMessage.textContent = data.error_message;
            els.errorMessage.classList.add('active');
        } else {
            els.errorMessage.classList.remove('active');
        }
    }

    function setLeakStatus(el, leaking) {
        const icon = el.querySelector('.status-icon');
        icon.className = 'status-icon ' + (leaking ? 'error' : 'healthy');
    }

    function headingToCardinal(heading) {
        const dirs = ['N','NNE','NE','ENE','E','ESE','SE','SSE','S','SSW','SW','WSW','W','WNW','NW','NNW'];
        return dirs[Math.round(heading / 22.5) % 16];
    }

    // Stale detection
    setInterval(() => {
        if (lastTelemetryTime > 0 && Date.now() - lastTelemetryTime > 3000) {
            els.gps.textContent = 'STALE';
        }
    }, 1000);
};
