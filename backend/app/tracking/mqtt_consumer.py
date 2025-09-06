# MQTT consumer to ingest vehicle position data and store in DB
import json
# Standard libraries for threading and MQTT communication
# threading is used to run the MQTT client loop in a separate thread.
import threading
# MQTT is a lightweight messaging protocol often used for IoT devices.
import paho.mqtt.client as mqtt
from app.config import settings
from sqlalchemy import text
from app.database import engine
from app.tracking.websocket import ws_manager

# MQTT topic pattern to subscribe to vehicle position updates
TOPIC = "vehicles/+/position"

# Callback function to handle incoming MQTT messages
def _on_message(client, userdata, msg):
    # Extract vehicle ID from topic and parse the JSON payload
    parts = msg.topic.split('/')
    vehicle_id = int(parts[1])
    # Decode the JSON payload
    payload = json.loads(msg.payload.decode())
    lat = payload['lat']
    lon = payload['lon']
    speed = payload.get('speed')


    # Insert the vehicle position into the database
    with engine.begin() as conn:
        conn.execute(text(
            """
            INSERT INTO vehicle_positions(vehicle_id, geom, speed_kph)
            VALUES (:vid, ST_SetSRID(ST_MakePoint(:lon,:lat),4326)::geography, :spd)
            """
        ), {"vid": vehicle_id, "lat": lat, "lon": lon, "spd": speed})

    # Push to websockets
    try:
        import asyncio
        asyncio.run(ws_manager.broadcast({
            "type": "vehicle_position",
            "vehicle_id": vehicle_id,
            "lat": lat,
            "lon": lon,
            "speed": speed
        }))
    except RuntimeError:
        # already in an event loop; ignore for brevity
        pass

# Start the MQTT client in a separate daemon thread
def start_mqtt_thread():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = _on_message
    client.connect(settings.mqtt_broker, settings.mqtt_port)
    client.subscribe(TOPIC)

    t = threading.Thread(target=client.loop_forever, daemon=True)
    t.start()
    return t
