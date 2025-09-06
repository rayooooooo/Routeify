-- SQL initialization script for PostgreSQL with PostGIS extension
-- Enables spatial features and sets up tables for locations, orders, vehicles, and live positions
CREATE EXTENSION IF NOT EXISTS postgis;

-- Locations: customers, depots, fuel, service
CREATE TABLE IF NOT EXISTS locations (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('customer','depot','fuel','service','warehouse','store')),
  address TEXT,
  geom GEOGRAPHY(POINT, 4326) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_locations_geom ON locations USING GIST(geom);


-- Orders: pickup/drop pairs, time windows
CREATE TABLE IF NOT EXISTS orders (
  id SERIAL PRIMARY KEY,
  customer_id INT REFERENCES locations(id),
  pickup_location_id INT REFERENCES locations(id),
  drop_location_id INT REFERENCES locations(id),
  demand INT DEFAULT 1,
  ready_ts TIMESTAMPTZ,
  due_ts TIMESTAMPTZ,
  status TEXT DEFAULT 'pending'
);

-- Vehicles
CREATE TABLE IF NOT EXISTS vehicles (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  capacity INT DEFAULT 50,
  start_location_id INT REFERENCES locations(id),
  end_location_id INT REFERENCES locations(id)
);

-- Live positions via MQTT
CREATE TABLE IF NOT EXISTS vehicle_positions (
  vehicle_id INT REFERENCES vehicles(id),
  ts TIMESTAMPTZ DEFAULT now(),
  geom GEOGRAPHY(POINT, 4326) NOT NULL,
  speed_kph NUMERIC,
  PRIMARY KEY (vehicle_id, ts)
);
CREATE INDEX IF NOT EXISTS idx_vehicle_positions_geom ON vehicle_positions USING GIST(geom);


-- Store traffic count data which is based on dummy data for now
-- Schema: id, count_point_id, ts, hour_of_day, geom, all_motor
CREATE TABLE IF NOT EXISTS traffic_counts(
    id SERIAL PRIMARY KEY,
    count_point_id INT NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    hour_of_day INT NOT NULL,
    geom GEOGRAPHY(POINT, 4326) NOT NULL,
    all_motor_vehicles INT
);
CREATE INDEX IF NOT EXISTS idx_traffic_counts_geom ON traffic_counts USING GIST(geom);
CREATE INDEX IF NOT EXISTS idx_traffic_counts_hour ON traffic_counts(hour_of_day);
