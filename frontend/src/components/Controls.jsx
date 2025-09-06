import React, { useState } from 'react';

// Added mileage and fuelCost as props
export default function Controls({ 
  routeInfo, 
  pointAddresses, 
  routes, 
  selectedRoutes, 
  setSelectedRoutes, 
  error, 
  isLoading, 
  loadingMessage 
}) {
  // State for user inputs to calculate fuel cost
  const [mileageKmPerLitre, setMileageKmPerLitre] = useState(15);
  const [fuelCostPerLitre, setFuelCostPerLitre] = useState(100);

  const toggleRoute = (routeType) => {
    const newSelected = new Set(selectedRoutes);
    if (newSelected.has(routeType)) {
      newSelected.delete(routeType);
    } else {
      newSelected.add(routeType);
    }
    setSelectedRoutes(newSelected);
  };

  const formatDistance = (meters) => {
    return meters >= 1000 ? `${(meters / 1000).toFixed(1)} km` : `${Math.round(meters)} m`;
  };

  const formatTime = (seconds) => {
    const minutes = Math.round(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const remainingMinutes = minutes % 60;
    
    if (hours > 0) {
      return `${hours}h ${remainingMinutes}m`;
    }
    return `${minutes}m`;
  };

  // Helper function to get the correct icon based on route type
  const getRouteIcon = (routeType) => {
    const icons = {
      fastest: '⚡',
      longest: '📏',
      shortest: '📏',
      alternative: '🔄'
    };
    return icons[routeType] || '🗺️';
  };

  // Helper function to get the display name for the route
  const getRouteDisplayName = (routeType) => {
    const names = {
      fastest: 'Fastest Route',
      longest: 'Longest Route',
      shortest: 'Alternate Route 1',
      alternative: 'Alternative Route 2'
    };
    return names[routeType] || routeType;
  };
  
  // Calculate fuel consumption and cost based on user inputs
  const calculateFuelConsumption = (distanceInMeters) => {
    // Handle division by zero for mileage
    if (mileageKmPerLitre <= 0) {
      return { fuelUsed: 'N/A', cost: 'N/A' };
    }
    const distanceInKm = distanceInMeters / 1000;
    const fuelUsed = distanceInKm / mileageKmPerLitre;
    const cost = fuelUsed * fuelCostPerLitre;
    
    return {
      fuelUsed: fuelUsed.toFixed(2),
      cost: cost.toFixed(2),
    };
  };

  return (
    <div className="control-panel">
      
      {/* Header Section */}
      <div className="control-header">
        <div className="header-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2L15.09 8.26L22 9L17 14L18.18 21L12 17.77L5.82 21L7 14L2 9L8.91 8.26L12 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <div className="header-content">
          <h1 className="header-title">GenAI Powered Route Optimization</h1>
          <p className="header-subtitle">AI-powered intelligent routing system</p>
        </div>
      </div>
      
      {/* User inputs for Mileage and Fuel Cost */}
      <div className="input-row" style={{ marginBottom: '1rem', display: 'flex', gap: '1rem', alignItems: 'center' }}>
        <label>
          Mileage (km/L):{' '}
          <input
            type="number"
            min="0"
            step="0.1"
            value={mileageKmPerLitre}
            onChange={(e) => setMileageKmPerLitre(parseFloat(e.target.value) || 0)}
          />
        </label>
        <label>
          Fuel Cost (₹/L):{' '}
          <input
            type="number"
            min="0"
            step="0.1"
            value={fuelCostPerLitre}
            onChange={(e) => setFuelCostPerLitre(parseFloat(e.target.value) || 0)}
          />
        </label>
      </div>

      {/* Instructions */}
      <div className="instruction-card">
        <div className="instruction-icon">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
            <path d="m9 12 2 2 4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
        </div>
        <span>Select waypoints on the map to generate optimal routes</span>
      </div>
      
      {/* Status Section */}
      {isLoading && loadingMessage && (
        <div className="status-card status-loading">
          <div className="loading-indicator">
            <div 
              className="loading-spinner"
              style={{
                width: '18px',
                height: '18px',
                border: '3px solid rgba(59, 130, 246, 0.3)',
                borderTop: '3px solid #3b82f6',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite',
                display: 'block',
                flexShrink: 0
              }}
            ></div>
          </div>
          <span className="status-text">{loadingMessage}</span>
        </div>
      )}
      
      {error && (
        <div className="status-card status-error">
          <div className="status-icon">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
              <line x1="15" y1="9" x2="9" y2="15" stroke="currentColor" strokeWidth="2"/>
              <line x1="9" y1="9" x2="15" y2="15" stroke="currentColor" strokeWidth="2"/>
            </svg>
          </div>
          <span className="status-text">{error}</span>
        </div>
      )}

      {!isLoading && routes.length > 0 && (
        <div className="status-card status-success">
          <div className="status-icon">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="m9 12 2 2 4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
            </svg>
          </div>
          <span className="status-text">Found {routes.length} optimal route{routes.length > 1 ? 's' : ''}</span>
        </div>
      )}

      {/* Waypoints Section */}
      {pointAddresses.length > 0 && (
        <div className="section">
          <div className="section-header">
            <h3 className="section-title">Waypoints</h3>
          </div>
          <div className="waypoint-list">
            <div className="waypoint-item">
              <div className="waypoint-marker origin">A</div>
              <div className="waypoint-content">
                <div className="waypoint-label">Origin</div>
                <div className="waypoint-address">{pointAddresses[0] || 'Loading...'}</div>
              </div>
            </div>
            {pointAddresses.length > 1 && (
              <div className="waypoint-item">
                <div className="waypoint-marker destination">B</div>
                <div className="waypoint-content">
                  <div className="waypoint-label">Destination</div>
                  <div className="waypoint-address">{pointAddresses[1] || 'Loading...'}</div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
      
      {/* Routes Section */}
      {routes.length > 0 && (
        <div className="section">
          <div className="section-header">
            <h3 className="section-title">Available Routes</h3>
            <div className="route-count">{routes.length}</div>
          </div>
          <div className="route-list">
            {routes.map((route, index) => {
              const { fuelUsed, cost } = calculateFuelConsumption(route.distance_m);
              return (
                <div 
                  key={index}
                  className={`route-card ${selectedRoutes.has(route.type) ? 'active' : ''}`}
                  style={{ '--route-color': route.color }}
                  onClick={() => toggleRoute(route.type)}
                >
                  <div className="route-card-header">
                    <div className="route-info">
                      <div className="route-icon">{getRouteIcon(route.type)}</div>
                      <div className="route-name">{getRouteDisplayName(route.type)}</div>
                    </div>
                    <div className="route-toggle">
                      <div className={`toggle-switch ${selectedRoutes.has(route.type) ? 'active' : ''}`}>
                        <div className="toggle-slider"></div>
                      </div>
                    </div>
                  </div>
                  
                  <div className="route-metrics">
                    <div className="metric">
                      <div className="metric-value">{formatDistance(route.distance_m)}</div>
                      <div className="metric-label">Distance</div>
                    </div>
                    <div className="metric-divider"></div>
                    <div className="metric">
                      <div className="metric-value">{formatTime(route.travel_time_s)}</div>
                      <div className="metric-label">Duration</div>
                    </div>
                    <div className="metric-divider"></div>
                    <div className="metric">
                      <div className="metric-value">₹{cost}</div>
                      <div className="metric-label">Estimated Fuel Cost</div>
                    </div>
                  </div>
                  
                  {route.description && (
                    <div className="route-description">
                      {route.description}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          
          <div className="route-hint">
            <div className="hint-icon">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2"/>
                <path d="m9 12 2 2 4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </div>
            <span>Toggle routes to show or hide them on the map</span>
          </div>
        </div>
      )}
    </div>
  );
}