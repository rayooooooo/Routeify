import React, { useRef, useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, Polyline, Popup, useMapEvents } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

//START: FIX FOR DEFAULT MARKER ICON + CUSTOM COLORS
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

// Create green marker icon for start point
const greenIcon = L.icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png',
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34]
});

// Create red marker icon for destination
const redIcon = L.icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34]
});

// Create orange marker icon for vehicle
const vehicleIcon = L.icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-orange.png',
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34]
});

// Default blue icon
let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34]
});

L.Marker.prototype.options.icon = DefaultIcon;
//END: FIX FOR DEFAULT MARKER ICON + CUSTOM COLORS

// Helper component to handle map click events
function MapClickHandler({ onMapClick }) {
  useMapEvents({
    click(e) {
      onMapClick(e.latlng);
    },
  });
  return null;
}

export default function MapView({ 
  routePoints, 
  polylines, 
  onMapClick, 
  isLoading, 
  enableSimulation = false, 
  simulationSpeed = 10 
}) {
  // Vehicle simulation state
  const [vehiclePos, setVehiclePos] = useState(null);
  const [simulationStatus, setSimulationStatus] = useState('idle');
  const wsRef = useRef(null);
  const [mapRef, setMapRef] = useState(null);

  // Zoom in on route selection
  useEffect(() => {
    if (mapRef && routePoints.length > 1) {
      const group = L.featureGroup(routePoints.map(pt => L.marker([pt.lat, pt.lng])));
      mapRef.fitBounds(group.getBounds().pad(0.3)); 
    }
  }, [mapRef, routePoints]);

  // Initialize WebSocket for vehicle simulation
  useEffect(() => {
    if (!enableSimulation || routePoints.length < 2) return;

    const start = { 
      lat: routePoints[0].lat, 
      lon: routePoints[0].lng 
    };
    const end = { 
      lat: routePoints[routePoints.length - 1].lat, 
      lon: routePoints[routePoints.length - 1].lng 
    };

    wsRef.current = new WebSocket("ws://localhost:8000/ws/simulate_vehicle");

    wsRef.current.onopen = () => {
      console.log("WebSocket connected for vehicle simulation");
      setSimulationStatus('running');
      wsRef.current.send(
        JSON.stringify({ start, end, speed: simulationSpeed })
      );
    };

    wsRef.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.position) {
          setVehiclePos({
            lat: data.position.lat,
            lng: data.position.lon
          });
        }
        if (data.status === "arrived") {
          setSimulationStatus('arrived');
          wsRef.current.close();
        }
        if (data.error) {
          setSimulationStatus('error');
          wsRef.current.close();
        }
      } catch (error) {
        console.error("Error parsing WebSocket message:", error);
      }
    };

    wsRef.current.onerror = (err) => {
      console.error("WebSocket error:", err);
      setSimulationStatus('error');
    };

    wsRef.current.onclose = () => {
      console.log("WebSocket connection closed");
    };

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [enableSimulation, routePoints, simulationSpeed]);

  // Reset vehicle position when route points change
  useEffect(() => {
    if (!enableSimulation) {
      setVehiclePos(null);
      setSimulationStatus('idle');
    }
  }, [enableSimulation, routePoints]);

  return (
    <div style={{ position: 'relative', height: '100vh' }}>
      <MapContainer
        center={[22.5726, 88.3639]}
        zoom={13}
        style={{ height: '100vh' }}
        whenCreated={setMapRef}
      >
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />

        <MapClickHandler onMapClick={onMapClick} />

        {/* Route point markers */}
        {routePoints.map((point, i) => (
          <Marker
            key={i}
            position={point}
            icon={i === 0 ? greenIcon : redIcon}
          >
            <Popup>
              <div style={{ textAlign: 'center', fontWeight: 'bold' }}>
                {i === 0 ? '🏁 Start Point' : '🎯 Destination'}
              </div>
            </Popup>
          </Marker>
        ))}

        {/* Vehicle marker */}
        {vehiclePos && (
          <Marker
            position={vehiclePos}
            icon={vehicleIcon}
          >
            <Popup>
              <div style={{ textAlign: 'center', fontWeight: 'bold' }}>
                🚗 Vehicle
                <br />
                <small>
                  Lat: {vehiclePos.lat.toFixed(6)}<br />
                  Lng: {vehiclePos.lng.toFixed(6)}
                </small>
              </div>
            </Popup>
          </Marker>
        )}

        {/* All route polylines with fade-in animation */}
        {polylines.map((line, i) => {
          const dashArray = {
            'fastest': '',
            'shortest': '10, 10',
            'alternative': '5, 5'
          };
          return (
            <Polyline
              key={line.id || `${line.type}-${i}`}
              positions={line.coords}
              color={line.color}
              weight={5}
              opacity={0.9}
              dashArray={dashArray[line.type] || ''}
              className="fade-in-route"
            />
          );
        })}
      </MapContainer>
   
      {/* Map Legend Overlay */}
      {polylines.length > 0 && (
        <div className="map-overlay">
          <div className="map-legend">
            <div style={{ fontWeight: 'bold', marginBottom: '8px', color: 'var(--text-primary)' }}>
              📊 Route Legend
            </div>
            {polylines.map((line, i) => (
              <div key={i} className="legend-item">
                <div
                  className="legend-line"
                  style={{
                    backgroundColor: line.color,
                    border: line.type === 'alternative 1' ? '2px dashed currentColor' :
                            line.type === 'alternative 2' ? '2px dotted currentColor' : 'none'
                  }}
                ></div>
                <span style={{ fontSize: '13px' }}>
                  {line.type.charAt(0).toUpperCase() + line.type.slice(1)}
                </span>
              </div>
            ))}
            
            {/* Vehicle simulation legend */}
            {enableSimulation && (
              <div className="legend-item">
                <div
                  className="legend-line"
                  style={{ backgroundColor: '#ff8c00' }}
                ></div>
                <span style={{ fontSize: '13px' }}>Vehicle</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Simulation Status Overlay */}
      {enableSimulation && (
        <div style={{
          position: 'absolute',
          bottom: '10px',
          right: '10px',
          background: 'rgba(255, 255, 255, 0.95)',
          padding: '12px',
          borderRadius: '8px',
          boxShadow: 'var(--shadow-md)',
          zIndex: 1000,
          minWidth: '150px'
        }}>
          <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>
            🚗 Simulation Status
          </div>
          <div style={{
            color: simulationStatus === 'running' ? '#10b981' :
                   simulationStatus === 'arrived' ? '#3b82f6' :
                   simulationStatus === 'error' ? '#ef4444' : '#6b7280',
            fontSize: '14px'
          }}>
            {simulationStatus === 'idle' && 'Ready to start'}
            {simulationStatus === 'running' && 'Vehicle moving...'}
            {simulationStatus === 'arrived' && 'Arrived at destination'}
            {simulationStatus === 'error' && 'Connection error'}
          </div>
          {vehiclePos && simulationStatus === 'running' && (
            <div style={{ fontSize: '12px', marginTop: '4px', color: '#6b7280' }}>
              Speed: {simulationSpeed} km/h
            </div>
          )}
        </div>
      )}
   
      {/* Loading Overlay */}
      {isLoading && (
        <div style={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          background: 'rgba(255, 255, 255, 0.95)',
          padding: '20px',
          borderRadius: '12px',
          boxShadow: 'var(--shadow-lg)',
          zIndex: 1000,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '12px',
          border: '2px solid var(--primary-blue)'
        }}>
        <div
            className="loading-spinner"
            style={{
              width: '32px',
              height: '32px',
              border: '4px solid var(--primary-blue)',
              borderTopColor: 'transparent'
            }}>
          </div>
          <div style={{
            color: 'var(--text-primary)',
            fontWeight: '600',
            fontSize: '16px'
          }}>
            Processing Routes...
          </div>
        </div>
      )}
    </div>
  );
}