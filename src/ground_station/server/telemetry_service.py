"""Telemetry enrichment and history tracking."""
import math
from collections import deque
from typing import List, Optional


class TelemetryService:
    """Enriches and tracks vessel telemetry history."""

    def __init__(self, max_history: int = 500):
        self._track: deque = deque(maxlen=max_history)
        self._home_lat: Optional[float] = None
        self._home_lon: Optional[float] = None

    def enrich(self, telemetry: dict) -> dict:
        """Add derived fields to telemetry data."""
        enriched = dict(telemetry)

        # Speed in knots
        if 'speed_over_ground' in telemetry:
            enriched['speed_knots'] = telemetry['speed_over_ground'] * 1.94384

        # Heading cardinal direction
        if 'heading' in telemetry:
            enriched['heading_cardinal'] = self._heading_to_cardinal(telemetry['heading'])

        # Distance from home
        if 'latitude' in telemetry and 'longitude' in telemetry:
            lat = telemetry['latitude']
            lon = telemetry['longitude']
            if self._home_lat is None:
                self._home_lat = lat
                self._home_lon = lon
            enriched['distance_from_home'] = self._haversine(
                self._home_lat, self._home_lon, lat, lon)

        # Battery status
        if 'battery_percent' in telemetry:
            bp = telemetry['battery_percent']
            if bp < 10:
                enriched['battery_status'] = 'critical'
            elif bp < 30:
                enriched['battery_status'] = 'warning'
            else:
                enriched['battery_status'] = 'healthy'

        # Track point
        if 'latitude' in telemetry and 'longitude' in telemetry:
            self._track.append({
                'lat': telemetry['latitude'],
                'lon': telemetry['longitude'],
                'ts': telemetry.get('timestamp', 0),
            })

        return enriched

    def get_track(self) -> list:
        """Return track history."""
        return list(self._track)

    def set_home(self, lat: float, lon: float):
        """Manually set home position."""
        self._home_lat = lat
        self._home_lon = lon

    def reset_home(self):
        """Reset home position (will use next GPS fix)."""
        self._home_lat = None
        self._home_lon = None

    @staticmethod
    def _heading_to_cardinal(heading: float) -> str:
        """Convert heading degrees to cardinal direction."""
        directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                      'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        idx = int((heading + 11.25) / 22.5) % 16
        return directions[idx]

    @staticmethod
    def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Distance in meters between two GPS coordinates."""
        R = 6371000
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
