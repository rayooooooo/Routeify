from fastapi import APIRouter
# SQLAlchemy is used to connect to databases, run SQL queries, and manage data in a flexible way.
from sqlalchemy import text
from app.database import engine

# Define the API router for vehicle-related endpoints
router = APIRouter(prefix="/vehicles", tags=["vehicles"])

# GET endpoint to list the latest positions of all vehicles
@router.get("")
async def list_live_positions():
    q = text(
        """
        SELECT vehicle_id,
               ST_Y(ST_AsText((geom::geometry))) as lat,
               ST_X(ST_AsText((geom::geometry))) as lon,
               speed_kph,
               ts
        FROM (
          SELECT vehicle_id, geom, speed_kph, ts,
                 ROW_NUMBER() OVER (PARTITION BY vehicle_id ORDER BY ts DESC) rn
          FROM vehicle_positions
        ) t
        WHERE rn=1
        ORDER BY vehicle_id
        """
    )
    with engine.connect() as conn:
        rows = conn.execute(q).mappings().all()
    return {"vehicles": [dict(r) for r in rows]}
# The list_live_positions endpoint queries the database for the latest position of each vehicle and returns it in a structured format.