"""Integration tests for ground station server.

Tests the full pipeline: command input -> validation -> MQTT publish (mocked).
"""
import sys
import os
import json
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.telemetry_service import TelemetryService
from server.command_service import CommandService
from server.websocket_manager import WebSocketManager


def test_full_command_pipeline():
    """Test command flows from CommandService through mock MQTT."""
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)

    # Mode command
    result = svc.set_mode(1)
    assert result['success'] is True
    call_args = mock_mqtt.publish_command.call_args
    assert call_args[0][0] == 'mode'
    payload = json.loads(json.dumps(call_args[0][1]))
    assert payload['mode'] == 1


def test_full_emergency_pipeline():
    """Emergency stop publishes to MQTT emergency topic."""
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.emergency_stop()
    assert result['success'] is True
    mock_mqtt.publish_command.assert_called_once_with(
        'emergency', {'reason': 'ground_station'})


def test_telemetry_enrichment_pipeline():
    """Telemetry flows through enrichment and produces derived fields."""
    svc = TelemetryService()
    raw = {
        'latitude': 39.9042,
        'longitude': 116.4074,
        'speed_over_ground': 2.5,
        'heading': 135.0,
        'battery_percent': 45,
        'battery_voltage': 14.2,
        'timestamp': 1000.0,
    }
    enriched = svc.enrich(raw)

    assert enriched['speed_knots'] > 0
    assert enriched['heading_cardinal'] == 'SE'
    assert enriched['battery_status'] == 'healthy'
    assert enriched['distance_from_home'] == 0  # First point is home

    # Second point
    raw2 = {**raw, 'latitude': 39.9142, 'longitude': 116.4074}
    enriched2 = svc.enrich(raw2)
    assert enriched2['distance_from_home'] > 0


def test_track_history_limit():
    """Track history respects max_history limit."""
    svc = TelemetryService(max_history=5)
    for i in range(10):
        svc.enrich({
            'latitude': 39.9 + i * 0.001,
            'longitude': 116.4,
            'timestamp': float(i),
        })
    track = svc.get_track()
    assert len(track) == 5
    assert track[0]['ts'] == 5.0  # Oldest remaining


def test_websocket_manager_broadcast():
    """Broadcast sends to all connected clients."""
    import asyncio

    manager = WebSocketManager()

    class FakeWebSocket:
        def __init__(self):
            self.messages = []

        async def accept(self):
            pass

        async def send_text(self, text):
            self.messages.append(json.loads(text))

    async def test():
        ws1 = FakeWebSocket()
        ws2 = FakeWebSocket()

        await manager.connect(ws1)
        await manager.connect(ws2)
        assert manager.connection_count == 2

        await manager.broadcast({'type': 'test', 'value': 42})
        assert ws1.messages[0] == {'type': 'test', 'value': 42}
        assert ws2.messages[0] == {'type': 'test', 'value': 42}

        manager.disconnect(ws1)
        assert manager.connection_count == 1

    asyncio.run(test())


def test_mode_validation_rejects_invalid():
    """Invalid mode values are rejected."""
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)

    for invalid_mode in [-1, 4, 5, 100]:
        result = svc.set_mode(invalid_mode)
        assert result['success'] is False


def test_mission_validation():
    """Mission commands validate GPS coordinates."""
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)

    # Invalid latitude
    result = svc.set_mission(latitude=91.0, longitude=0.0)
    assert result['success'] is False

    # Invalid longitude
    result = svc.set_mission(latitude=0.0, longitude=181.0)
    assert result['success'] is False

    # Valid
    result = svc.set_mission(latitude=39.9, longitude=116.4)
    assert result['success'] is True
