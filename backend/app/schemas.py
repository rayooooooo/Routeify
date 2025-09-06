from pydantic import BaseModel
from typing import List, Optional

# Pydantic models for request and response validation
class LatLon(BaseModel):
    lat: float
    lon: float

    
class RouteRequest(BaseModel):
    source: LatLon
    target: LatLon

class RouteOption(BaseModel):
    type: str  # "fastest", "shortest", "alternative"
    name: str
    polyline: list  # list of [lat, lon]
    distance_m: float
    travel_time_s: float
    color: str
    description: str

class RouteResponse(BaseModel):
    polyline: list # list of [lat, lon] - for backward compatibility
    distance_m: float
    travel_time_s: float

class MultiRouteResponse(BaseModel):
    routes: List[RouteOption]

class Stop(BaseModel):
    id: int
    lat: float
    lon: float
    demand: int = 1
    ready_ts: Optional[str] = None
    due_ts: Optional[str] = None

class VehicleSpec(BaseModel):
    id: int
    start: LatLon
    end: Optional[LatLon] = None
    capacity: int = 50

class OptimizeRequest(BaseModel):
    vehicles: List[VehicleSpec]
    stops: List[Stop]

class OptimizeResponse(BaseModel):
    routes: dict
