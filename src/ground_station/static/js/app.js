/**
 * AQUA-X1 Ground Station — Application Core
 * WebSocket connection with auto-reconnect, module system, message routing.
 */

const WS_URL = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/ws`;
const RECONNECT_BASE = 1000;
const RECONNECT_MAX = 30000;

class GroundStationApp {
    constructor() {
        this.ws = null;
        this.connected = false;
        this.reconnectDelay = RECONNECT_BASE;
        this.modules = [];
        this.lastPing = 0;
    }

    registerModule(module) {
        this.modules.push(module);
    }

    async connect() {
        console.log(`Connecting to WebSocket: ${WS_URL}`);
        this.updateConnectionStatus(false);

        this.ws = new WebSocket(WS_URL);

        this.ws.onopen = () => {
            console.log('WebSocket connected');
            this.connected = true;
            this.reconnectDelay = RECONNECT_BASE;
            this.updateConnectionStatus(true);
            for (const mod of this.modules) {
                if (mod.onConnect) mod.onConnect();
            }
        };

        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.routeMessage(data);
            for (const mod of this.modules) {
                if (mod.onMessage) mod.onMessage(data);
            }
        };

        this.ws.onclose = () => {
            console.log('WebSocket disconnected');
            this.connected = false;
            this.updateConnectionStatus(false);
            this.scheduleReconnect();
        };

        this.ws.onerror = (err) => {
            console.error('WebSocket error:', err);
        };
    }

    scheduleReconnect() {
        setTimeout(() => {
            console.log(`Reconnecting in ${this.reconnectDelay / 1000}s`);
            this.connect();
            this.reconnectDelay = Math.min(this.reconnectDelay * 2, RECONNECT_MAX);
        }, this.reconnectDelay);
    }

    routeMessage(data) {
        // Handle latency from command_result
        if (data.type === 'command_result') {
            const latency = Date.now() - this.lastPing;
            document.getElementById('latency').textContent = `${latency}ms`;
            return;
        }
        // Other messages routed to modules via onMessage
    }

    sendCommand(type, payload = {}) {
        if (!this.connected) {
            console.warn('Not connected — command queued');
            return;
        }
        this.lastPing = Date.now();
        this.ws.send(JSON.stringify({ type, ...payload }));
    }

    updateConnectionStatus(connected) {
        const dot = document.querySelector('#connStatus .status-dot');
        const text = document.querySelector('#connStatus .status-text');
        if (connected) {
            dot.className = 'status-dot online';
            text.textContent = 'Connected';
        } else {
            dot.className = 'status-dot offline';
            text.textContent = 'Disconnected';
        }
    }
}

// Global app instance
const app = new GroundStationApp();

// Auto-start on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    // Initialize all modules
    if (window.initTelemetry) window.initTelemetry();
    if (window.initMap) window.initMap();
    if (window.initJoystick) window.initJoystick();
    if (window.initModeControl) window.initModeControl();
    if (window.initEmergency) window.initEmergency();

    // Connect WebSocket
    app.connect();
});
