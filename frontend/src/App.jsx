import React, { useState, useEffect } from 'react';
import { getRoute, getAddressFromLatLng, getMultipleRoutes } from './api';
import MapView from './components/MapView';
import Controls from './components/Controls';
import './App.css';
import Chatbox from './components/Chatbox';

export default function App() {
  const [routePoints, setRoutePoints] = useState([]);
  const [pointAddresses, setPointAddresses] = useState([]);
  const [polylines, setPolylines] = useState([]);
  const [routes, setRoutes] = useState([]); 
  const [selectedRoutes, setSelectedRoutes] = useState(new Set(['fastest', 'shortest', 'alternative']));
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingMessage, setLoadingMessage] = useState('');
  const [simulationActive, setSimulationActive] = useState(false);

  // Mileage (km per litre) and fuel cost (per litre) state
  const [mileageKmPerLitre, setMileageKmPerLitre] = useState(15); // Default: 15 km/L
  const [fuelCostPerLitre, setFuelCostPerLitre] = useState(104); // Default: 104 INR/L

  const handleMapClick = async (latlng) => {
    const { lat, lng } = latlng;
    try {
      setRoutePoints(prevPoints => {
        const newPoints = prevPoints.length >= 2 ? [latlng] : [...prevPoints, latlng];
        (async () => {
          const addresses = await Promise.all(newPoints.map(p => getAddressFromLatLng(p.lat, p.lng)));
          setPointAddresses(addresses);
        })();
        return newPoints;
      });
      setPolylines([]);
      setRoutes([]); 
      setError(null);
    } catch (err) {
      console.error("Error getting location details:", err);
      setError("Failed to get location details");
    }
  };

  useEffect(() => {
    if (routePoints.length === 2) {
      const [startPoint, endPoint] = routePoints;
      const fetchMultipleRoutes = async () => {
        setIsLoading(true);
        setLoadingMessage('Calculating optimal routes...');
        setError(null);
        try {
          const response = await getMultipleRoutes(
            { lat: startPoint.lat, lon: startPoint.lng },
            { lat: endPoint.lat, lon: endPoint.lng }
          );
          if (response && response.routes && response.routes.length > 0) {
            setRoutes(response.routes);
            const newPolylines = response.routes.map((route, index) => ({
              id: `${route.type}-${index}`,
              coords: route.polyline,
              color: route.color,
              type: route.type,
            }));
            setPolylines(newPolylines);
            setLoadingMessage('Routes calculated successfully!');
            setTimeout(() => {
              setLoadingMessage('');
              setIsLoading(false);
            }, 2000);
          } else { throw new Error("API did not return valid routes."); }
        } catch (err) {
          console.error("Failed to fetch routes:", err);
          setError("Could not calculate routes. Check the browser console for details.");
          setIsLoading(false);
          setLoadingMessage('');
        }
      };
      fetchMultipleRoutes();
    }
  }, [routePoints]);

  useEffect(() => {
    setSimulationActive(false);
  }, [routePoints]);

  const filteredPolylines = polylines.filter(polyline => 
    selectedRoutes.has(polyline.type)
  );

  const [showWaypointInput, setShowWaypointInput] = useState(false);
  const [waypointInputs, setWaypointInputs] = useState({
    startLat: '',
    startLng: '',
    endLat: '',
    endLng: ''
  });

  // Handle manual waypoint input
  const handleWaypointInputChange = (e) => {
    const { name, value } = e.target;
    setWaypointInputs(prev => ({ ...prev, [name]: value }));
  };

  const handleWaypointSubmit = async (e) => {
    e.preventDefault();
    const { startLat, startLng, endLat, endLng } = waypointInputs;
    if (
      startLat && startLng && endLat && endLng &&
      !isNaN(parseFloat(startLat)) && !isNaN(parseFloat(startLng)) &&
      !isNaN(parseFloat(endLat)) && !isNaN(parseFloat(endLng))
    ) {
      const start = { lat: parseFloat(startLat), lng: parseFloat(startLng) };
      const end = { lat: parseFloat(endLat), lng: parseFloat(endLng) };
      setRoutePoints([start, end]);
      // Fetch addresses for these points
      const addresses = await Promise.all([
        getAddressFromLatLng(start.lat, start.lng),
        getAddressFromLatLng(end.lat, end.lng)
      ]);
      setPointAddresses(addresses);
      setShowWaypointInput(false);
      setPolylines([]);
      setError(null);
    } else {
      setError("Please enter valid latitude and longitude values for both points.");
    }
  };

  return (
    <div className="app-container">
      <div className="controls">
        <Controls 
          pointAddresses={pointAddresses} 
          routes={routes}
          selectedRoutes={selectedRoutes}
          setSelectedRoutes={setSelectedRoutes}
          error={error}
          isLoading={isLoading}
          loadingMessage={loadingMessage}
          mileageKmPerLitre={mileageKmPerLitre}
          setMileageKmPerLitre={setMileageKmPerLitre}
          fuelCostPerLitre={fuelCostPerLitre}
          setFuelCostPerLitre={setFuelCostPerLitre}
        />

        {/* Select Waypoint Button and Input Form */}
        <button
          style={{ margin: '8px', width: 'calc(100% - 16px)' }}
          onClick={() => setShowWaypointInput((prev) => !prev)}
        >
          Select Waypoint
        </button>
        {showWaypointInput && (
          <form onSubmit={handleWaypointSubmit} style={{ margin: '8px 0', padding: '8px', background: '#f9f9f9', borderRadius: '6px' }}>
            <div style={{ marginBottom: '8px' }}>
              <label>Start Point: </label>
              <input
                type="text"
                name="startLat"
                placeholder="Latitude"
                value={waypointInputs.startLat}
                onChange={handleWaypointInputChange}
                style={{ width: '80px', marginRight: '4px' }}
              />
              <input
                type="text"
                name="startLng"
                placeholder="Longitude"
                value={waypointInputs.startLng}
                onChange={handleWaypointInputChange}
                style={{ width: '80px' }}
              />
            </div>
            <div style={{ marginBottom: '8px' }}>
              <label>End Point: </label>
              <input
                type="text"
                name="endLat"
                placeholder="Latitude"
                value={waypointInputs.endLat}
                onChange={handleWaypointInputChange}
                style={{ width: '80px', marginRight: '4px' }}
              />
              <input
                type="text"
                name="endLng"
                placeholder="Longitude"
                value={waypointInputs.endLng}
                onChange={handleWaypointInputChange}
                style={{ width: '80px' }}
              />
            </div>
            <button type="submit" style={{ width: '100%' }} disabled={isLoading}>Set Waypoints</button>
          </form>
        )}

        {/* 
          Pass the full routes array and the dynamic mileage/fuel cost values to the Chatbox.
        */}
        <Chatbox 
          routes={routes} 
          mileage={mileageKmPerLitre} 
          fuelCost={fuelCostPerLitre} 
        />
        
        <button
          style={{ margin: '16px', width: 'calc(100% - 32px)' }}
          disabled={routePoints.length < 2 || isLoading || simulationActive}
          onClick={() => setSimulationActive(true)}
        >
          Start Simulation
        </button>
      </div>
      <div className="map">
        <MapView
          routePoints={routePoints}
          polylines={filteredPolylines}
          onMapClick={handleMapClick}
          isLoading={isLoading}
          enableSimulation={simulationActive}
        />
      </div>
    </div>
  );
}