import osmnx as ox
import os

# --- Configuration ---
CITY = "Kolkata, India"
# This path matches the one used in your Docker setup
OUTPUT_PATH = os.path.join("data", "graph_cache", "city.graphml")

# --- Main Script ---
print(f"Attempting to download road network for {CITY}...")
print("This may take a very long time (potentially over an hour). Please be patient.")
print("-" * 30)

try:
    # Create the directory if it doesn't exist
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    # Download the graph data from OpenStreetMap
    graph = ox.graph_from_place(CITY, network_type='drive')

    # Save the graph to the file
    ox.save_graphml(graph, filepath=OUTPUT_PATH)

    print("-" * 30)
    print(f"SUCCESS: Graph for {CITY} was downloaded and saved to:")
    print(OUTPUT_PATH)

except Exception as e:
    print("-" * 30)
    print(f"ERROR: An error occurred during the process: {e}")