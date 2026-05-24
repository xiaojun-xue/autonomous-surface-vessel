"""AQUA-X1 Ground Station Server.

FastAPI application that bridges MQTT (vessel communication) to WebSocket (browser clients).
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from starlette.requests import Request

from .websocket_manager import WebSocketManager
from .mqtt_client import MqttBridgeClient
from .telemetry_service import TelemetryService
from .command_service import CommandService


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    mqtt_client = MqttBridgeClient(
        broker=os.environ.get('MQTT_BROKER', 'broker.emqx.io'),
        port=int(os.environ.get('MQTT_PORT', '1883')),
        vessel_id=os.environ.get('VESSEL_ID', 'aqua-x1-001'),
        username=os.environ.get('MQTT_USERNAME', ''),
        password=os.environ.get('MQTT_PASSWORD', ''),
        ws_manager=app.state.ws_manager,
    )
    mqtt_client.connect()
    app.state.mqtt_client = mqtt_client
    app.state.telemetry = TelemetryService()
    app.state.commands = CommandService(mqtt_client)

    yield

    # Shutdown
    mqtt_client.disconnect()


app = FastAPI(title="AQUA-X1 Ground Station", lifespan=lifespan)
app.state.ws_manager = WebSocketManager()

# Serve static files and templates
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the ground station web interface."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket connection for real-time telemetry and commands."""
    ws_manager = app.state.ws_manager
    await ws_manager.connect(websocket)
    try:
        while True:
            # Receive commands from browser
            data = await websocket.receive_json()
            cmd_type = data.get("type")

            cmd_svc = app.state.commands
            result = {"type": "command_result", "command": cmd_type}

            if cmd_type == "mode":
                result.update(cmd_svc.set_mode(data.get("mode", 0)))
            elif cmd_type == "motor":
                result.update(cmd_svc.set_motor(data.get("commands", [])))
            elif cmd_type == "mission":
                result.update(cmd_svc.set_mission(
                    data.get("latitude", 0), data.get("longitude", 0),
                    data.get("approach_radius_m", 3.0),
                    data.get("cruise_speed_ms", 1.0),
                ))
            elif cmd_type == "emergency":
                result.update(cmd_svc.emergency_stop())
            else:
                result["success"] = False
                result["error"] = f"Unknown command: {cmd_type}"

            await websocket.send_json(result)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@app.get("/api/track")
async def get_track():
    """Get vessel track history."""
    return {"track": app.state.telemetry.get_track()}


@app.get("/api/health")
async def health():
    """Server health check."""
    return {
        "status": "ok",
        "ws_connections": app.state.ws_manager.connection_count,
        "vessel_id": os.environ.get('VESSEL_ID', 'aqua-x1-001'),
    }
