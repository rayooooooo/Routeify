from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric
# Import JSONB for PostgreSQL JSON support
from sqlalchemy.dialects.postgresql import JSONB
# Import relationship for ORM relationships
from sqlalchemy.orm import relationship
# Import Geography type for geospatial data
from geoalchemy2 import Geography
from app.database import Base

# Define ORM models for the database tables
# Each class represents a table in the database with its columns and relationships.
# The models include Location, Order, Vehicle, VehiclePosition, and TrafficIncident.
# These models map to the corresponding tables in the PostgreSQL database.


class Location(Base):
    __tablename__ = "locations"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    address = Column(String)
    geom = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('locations.id'))
    pickup_location_id = Column(Integer, ForeignKey('locations.id'))
    drop_location_id = Column(Integer, ForeignKey('locations.id'))
    demand = Column(Integer, default=1)
    ready_ts = Column(DateTime)
    due_ts = Column(DateTime)
    status = Column(String, default='pending')

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    capacity = Column(Integer, default=50)
    start_location_id = Column(Integer, ForeignKey('locations.id'))
    end_location_id = Column(Integer, ForeignKey('locations.id'))

class VehiclePosition(Base):
    __tablename__ = "vehicle_positions"
    vehicle_id = Column(Integer, ForeignKey('vehicles.id'), primary_key=True)
    ts = Column(DateTime, primary_key=True)
    geom = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    speed_kph = Column(Numeric)

class TrafficIncident(Base):
    __tablename__ = "traffic_counts"
    id = Column(Integer, primary_key=True)
    ts = Column(DateTime)
    geom = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    radius_m = Column(Integer, default=300)
    speed_factor = Column(Numeric, default=0.6)
