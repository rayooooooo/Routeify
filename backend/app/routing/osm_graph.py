import os
# Module to load and manage the OpenStreetMap graph for routing
import osmnx as ox
# NetworkX is a library for creating, manipulating, and studying complex graphs.
import networkx as nx
from app.config import settings

# Global variable to hold the graph in memory
G = None

# Load the graph from a GraphML file, calculating edge travel times if not already present
def load_graph():
    global G
    path = settings.graphml_path
    if os.path.exists(path):
        print(f"--- LOADING GRAPH FROM DISK: {path} ---")
        G = ox.load_graphml(path)
        # If edge travel times are not precomputed, calculating them now
        # This assumes each edge has a 'length' attribute in meters and a 'speed_kph' attribute in km/h.
        # If 'speed_kph' is missing, a default speed from settings is used.
        if not all('base_time_s' in data for _, _, data in G.edges(data=True)):
            print("--- Calculating edge travel times... ---")
            for u, v, data in G.edges(data=True):
                speed_kph = data.get('speed_kph', settings.default_speed_kph)
                data['base_time_s'] = data['length'] / (speed_kph * 1000 / 3600)

# Function to get the graph, loading it if not already in memory
def get_graph() -> nx.MultiDiGraph:
    if G is None:
        print("--- WARNING: Graph not found in memory, attempting to load now... ---")
        load_graph()
    return G