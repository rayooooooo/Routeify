from pydantic import BaseModel
import os

class Settings(BaseModel):
    database_url: str = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@localhost:5432/transport")
    mqtt_broker: str = os.getenv("MQTT_BROKER", "localhost")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    city_name: str = os.getenv("CITY_NAME", "Kolkata, India")
    graphml_path: str = os.getenv("GRAPHML_PATH", "/app/data/graph_cache/city.graphml")
    default_speed_kph: float = float(os.getenv("DEFAULT_SPEED_KPH", "30"))
    gemini_api_key: str = os.getenv("AIzaSyBRUGqLWpCTccYgANlfUfIh_WWq9NVGAQg")

settings = Settings()
