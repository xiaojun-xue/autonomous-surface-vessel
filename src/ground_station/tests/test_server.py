"""Tests for ground station server components."""
import sys
import os

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.telemetry_service import TelemetryService
from server.command_service import CommandService
from server.websocket_manager import WebSocketManager
from server.mqtt_client import MqttBridgeClient
from unittest.mock import MagicMock


def test_telemetry_enrichment():
    svc = TelemetryService()
    data = {
        'latitude': 39.9, 'longitude': 116.4,
        'speed_over_ground': 2.0, 'heading': 45.0,
        'battery_percent': 50,
    }
    enriched = svc.enrich(data)
    assert 'speed_knots' in enriched
    assert 'heading_cardinal' in enriched
    assert 'distance_from_home' in enriched
    assert 'battery_status' in enriched


def test_battery_status_healthy():
    svc = TelemetryService()
    data = {'latitude': 0, 'longitude': 0, 'battery_percent': 80}
    enriched = svc.enrich(data)
    assert enriched['battery_status'] == 'healthy'


def test_battery_status_warning():
    svc = TelemetryService()
    data = {'latitude': 0, 'longitude': 0, 'battery_percent': 25}
    enriched = svc.enrich(data)
    assert enriched['battery_status'] == 'warning'


def test_battery_status_critical():
    svc = TelemetryService()
    data = {'latitude': 0, 'longitude': 0, 'battery_percent': 5}
    enriched = svc.enrich(data)
    assert enriched['battery_status'] == 'critical'


def test_heading_cardinal():
    assert TelemetryService._heading_to_cardinal(0) == 'N'
    assert TelemetryService._heading_to_cardinal(90) == 'E'
    assert TelemetryService._heading_to_cardinal(180) == 'S'
    assert TelemetryService._heading_to_cardinal(270) == 'W'


def test_track_history():
    svc = TelemetryService(max_history=3)
    for i in range(5):
        svc.enrich({'latitude': float(i), 'longitude': float(i), 'timestamp': i})
    track = svc.get_track()
    assert len(track) == 3  # Limited to max_history


def test_command_service_mode():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.set_mode(1)
    assert result['success'] is True
    mock_mqtt.publish_command.assert_called_once()


def test_command_service_invalid_mode():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.set_mode(99)
    assert result['success'] is False
    assert 'error' in result


def test_command_service_motor_valid():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.set_motor([
        {'thruster_id': 1, 'thrust_ratio': 0.5},
        {'thruster_id': 2, 'thrust_ratio': -0.3},
    ])
    assert result['success'] is True


def test_command_service_motor_invalid_ratio():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.set_motor([
        {'thruster_id': 1, 'thrust_ratio': 2.0},  # Out of range
    ])
    assert result['success'] is False


def test_command_service_emergency():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.emergency_stop()
    assert result['success'] is True
    mock_mqtt.publish_command.assert_called_once_with('emergency', {'reason': 'ground_station'})


def test_command_service_mission_invalid():
    mock_mqtt = MagicMock()
    svc = CommandService(mock_mqtt)
    result = svc.set_mission(latitude=999, longitude=0)
    assert result['success'] is False


def test_websocket_manager_connect_disconnect():
    import asyncio
    from unittest.mock import AsyncMock
    manager = WebSocketManager()
    mock_ws = MagicMock()
    mock_ws.accept = AsyncMock()

    async def test():
        await manager.connect(mock_ws)
        assert manager.connection_count == 1
        manager.disconnect(mock_ws)
        assert manager.connection_count == 0

    asyncio.run(test())
