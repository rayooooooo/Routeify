# Utility functions for geographic calculations
from shapely.geometry import Point
# Shapely is a library for manipulation and analysis of planar geometric objects.
from shapely.ops import nearest_points
from typing import Tuple
import osmnx as ox

# Finding the nearest point on a linestring to a given point
def nearest_node(G, lat: float, lon: float) -> int:
    return ox.distance.nearest_nodes(G, X=lon, Y=lat)

# Calculating travel time for an edge given its length in meters and speed in km/h
def edge_travel_time(length_m: float, speed_kph: float) -> float:
    speed_mps = (speed_kph * 1000) / 3600.0
    return length_m / max(speed_mps, 0.1)
