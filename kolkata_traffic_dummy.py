import pandas as pd
import numpy as np
import os

# --- Configuration ---
NUM_ROWS = 50000
OUTPUT_FILENAME = "kolkata_traffic_large_dummy.csv"
OUTPUT_PATH = os.path.join("data", OUTPUT_FILENAME)

# Bounding box for Kolkata to generate realistic coordinates
KOLKATA_BOUNDS = {
    "lat_min": 22.45, "lat_max": 22.65,
    "lon_min": 88.25, "lon_max": 88.45
}

# Define some known busy areas to create traffic "hotspots"
HOTSPOTS = [
    {"name": "Esplanade", "lat": 22.5668, "lon": 88.3542, "radius": 0.02, "intensity": 3000},
    {"name": "Howrah Station", "lat": 22.5847, "lon": 88.3426, "radius": 0.03, "intensity": 4000},
    {"name": "Park Street", "lat": 22.5512, "lon": 88.3588, "radius": 0.015, "intensity": 2500},
    {"name": "Gariahat", "lat": 22.5176, "lon": 88.3689, "radius": 0.02, "intensity": 2800}
]

def generate_dataset():
    """Generates a large dummy traffic dataset for Kolkata."""
    print(f"Generating {NUM_ROWS} rows of dummy traffic data for Kolkata...")

    # Generate random base coordinates
    lats = np.random.uniform(KOLKATA_BOUNDS["lat_min"], KOLKATA_BOUNDS["lat_max"], NUM_ROWS)
    lons = np.random.uniform(KOLKATA_BOUNDS["lon_min"], KOLKATA_BOUNDS["lon_max"], NUM_ROWS)

    # Generate random base vehicle counts
    vehicle_counts = np.random.randint(50, 500, NUM_ROWS)

    # Add extra traffic around hotspots to make it more realistic
    for spot in HOTSPOTS:
        # Find indices of points that are inside the hotspot's radius
        indices = np.where(
            (np.abs(lats - spot["lat"]) < spot["radius"]) &
            (np.abs(lons - spot["lon"]) < spot["radius"])
        )[0]
        # Add a higher random traffic count to these points
        vehicle_counts[indices] += np.random.randint(500, spot["intensity"], len(indices))

    # Create the pandas DataFrame
    df = pd.DataFrame({
        'latitude': lats,
        'longitude': lons,
        'all_motor_vehicles': vehicle_counts
    })

    # Ensure the 'data' directory exists
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    # Save the DataFrame to a CSV file
    df.to_csv(OUTPUT_PATH, index=False)

    print("-" * 30)
    print(f"SUCCESS: Dataset created successfully!")
    print(f"File saved to: {OUTPUT_PATH}")

if __name__ == "__main__":
    generate_dataset()