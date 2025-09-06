import pandas as pd
from sqlalchemy import create_engine, text
import os
from datetime import datetime

# --- Configuration ---
CSV_PATH = "/app/data/kolkata_traffic_large_dummy.csv"
DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@db:5432/transport")
CHUNK_SIZE = 10000 # Process 10,000 rows at a time

def main():
    print(f"Loading data from {CSV_PATH} in chunks of {CHUNK_SIZE} rows...")
    
    engine = create_engine(DB_URL)
    
    # --- FIX: Clear the correct table ---
    with engine.begin() as conn:
        print("Clearing old traffic counts...")
        conn.execute(text("DELETE FROM traffic_counts;"))

    total_ingested = 0
    df_iterator = pd.read_csv(CSV_PATH, chunksize=CHUNK_SIZE, low_memory=False)

    for i, chunk_df in enumerate(df_iterator):
        print(f"Processing chunk #{i+1}...")
        
        # Ingest all rows from the dummy data
        if not chunk_df.empty:
            print(f"  Found {len(chunk_df)} records in this chunk. Ingesting...")
            with engine.begin() as conn:
                for index, row in chunk_df.iterrows():
                    # --- FIX: Insert into the correct table with the correct columns ---
                    conn.execute(text(
                        """
                        INSERT INTO traffic_counts(count_point_id, ts, hour_of_day, geom, all_motor_vehicles)
                        VALUES (:count_point_id, :ts, :hour, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography, :vehicles)
                        """
                    ), {
                        "count_point_id": index, # Use row index as a dummy ID
                        "ts": datetime.now(), # Use current time as a dummy timestamp
                        "hour": datetime.now().hour, # Use current hour
                        "lat": float(row['latitude']), 
                        "lon": float(row['longitude']),
                        "vehicles": int(row['all_motor_vehicles'])
                    })
            total_ingested += len(chunk_df)

    print("-" * 30)
    print(f"Ingestion complete! Total records ingested: {total_ingested}")

if __name__ == "__main__":
    main()