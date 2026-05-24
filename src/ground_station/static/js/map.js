/**
 * Leaflet map module — vessel position, track history, detections.
 */
window.initMap = function() {
    const map = L.map('map', {
        center: [30.0, 120.0],
        zoom: 15,
        zoomControl: true,
    });

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap',
        maxZoom: 19,
    }).addTo(map);

    // Vessel marker with heading icon
    const vesselIcon = L.divIcon({
        className: 'vessel-marker',
        html: `<div style="transform: rotate(0deg); font-size: 24px; filter: drop-shadow(0 0 4px rgba(52,152,219,0.8));">⛵</div>`,
        iconSize: [30, 30],
        iconAnchor: [15, 15],
    });

    let vesselMarker = null;
    let homeMarker = null;
    const trackLine = L.polyline([], { color: '#4caf50', weight: 3, opacity: 0.8 }).addTo(map);
    const track = [];

    app.registerModule({
        onMessage(data) {
            if (data.type === 'telemetry' && data.latitude && data.longitude) {
                updateVesselPosition(data);
            } else if (data.type === 'detection' && data.distance > 0) {
                showDetection(data);
            }
        }
    });

    function updateVesselPosition(data) {
        const lat = data.latitude;
        const lon = data.longitude;
        const heading = data.heading || 0;

        // Update or create marker
        if (!vesselMarker) {
            vesselMarker = L.marker([lat, lon], { icon: vesselIcon }).addTo(map);
            map.setView([lat, lon], map.getZoom());
        } else {
            vesselMarker.setLatLng([lat, lon]);
            // Update heading rotation
            const el = vesselMarker.getElement();
            if (el) {
                const inner = el.querySelector('div');
                if (inner) inner.style.transform = `rotate(${heading}deg)`;
            }
        }

        // Track history
        track.push([lat, lon]);
        if (track.length > 500) track.shift();
        trackLine.setLatLngs(track);

        // Set home on first position
        if (!homeMarker) {
            homeMarker = L.marker([lat, lon], {
                icon: L.divIcon({
                    className: 'home-marker',
                    html: '<div style="color: #ff9800; font-size: 18px;">🏠</div>',
                    iconSize: [20, 20],
                })
            }).addTo(map).bindPopup('Home / Launch Position');
        }
    }

    function showDetection(data) {
        // Approximate detection position using vessel heading + bearing
        const marker = vesselMarker;
        if (!marker) return;

        const vesselLat = marker.getLatLng().lat;
        const vesselLon = marker.getLatLng().lng;
        const heading = data.heading || 0;

        // Simple approximation: place detection at estimated distance along heading
        const distMeters = data.distance;
        const bearingRad = (heading + (data.bearing || 0)) * Math.PI / 180;
        const R = 6371000;
        const d = distMeters / R;

        const detLat = Math.asin(
            Math.sin(vesselLat * Math.PI / 180) * Math.cos(d) +
            Math.cos(vesselLat * Math.PI / 180) * Math.sin(d) * Math.cos(bearingRad)
        ) * 180 / Math.PI;
        const detLon = (vesselLon * Math.PI / 180 +
            Math.atan2(Math.sin(bearingRad) * Math.sin(d) * Math.cos(vesselLat * Math.PI / 180),
                       Math.cos(d) - Math.sin(vesselLat * Math.PI / 180) * Math.sin(detLat * Math.PI / 180))
        ) * 180 / Math.PI;

        const colors = { boat: '#f44336', buoy: '#ff9800', person: '#e91e63', obstacle: '#9e9e9e' };
        const color = colors[data.class_name] || '#607d8b';

        L.circle([detLat, detLon], {
            radius: distMeters * 0.1,
            color: color,
            fillColor: color,
            fillOpacity: 0.3,
        }).addTo(map).bindPopup(
            `${data.class_name} — ${(distMeters).toFixed(0)}m away (${(data.confidence * 100).toFixed(0)}%)`
        );
    }

    // Click to set waypoint
    map.on('click', (e) => {
        const { lat, lng } = e.latlng;
        app.sendCommand('mission', { latitude: lat, longitude: lng });
        L.marker([lat, lng], {
            icon: L.divIcon({
                className: 'waypoint-marker',
                html: '<div style="color: #4caf50; font-size: 16px;">📍</div>',
                iconSize: [16, 16],
            })
        }).addTo(map).bindPopup(`Waypoint (${lat.toFixed(4)}, ${lng.toFixed(4)})`);
    });
};
