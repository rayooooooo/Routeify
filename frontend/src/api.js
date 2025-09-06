// This defines the backend server address.
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';

//Fetches the live positions of all vehicles.
export async function fetchVehicles() {
  const res = await fetch(`${API}/vehicles`);
  return res.json();
}

/**
 * Sends a request to the backend to solve a multi-stop vehicle routing problem.
 * @param {object} payload - The optimization request body.
 */
export async function postOptimize(payload) {
  const res = await fetch(`${API}/optimize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

/**
 * Gets a human-readable street address from geographic coordinates.
 * @param {number} lat - Latitude
 * @param {number} lon - Longitude
 */
export async function getAddressFromLatLng(lat, lon) {
  try {
    const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lon}`);
    if (!response.ok) {
        throw new Error('Network response was not ok');
    }
    const data = await response.json();
    return data.display_name || "Address not found";
  } catch (error) {
    console.error("Failed to fetch address:", error);
    return "Could not fetch address";
  }
}

/**
 * Gets the shortest path route between two points from the backend.
 * @param {object} source - The starting point { lat, lon }.
 * @param {object} target - The ending point { lat, lon }.
 */
export async function getRoute(source, target) {
  const res = await fetch(`${API}/route`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source, target }),
  });
  if (!res.ok) {
    throw new Error(`API request failed with status ${res.status}`);
  }
  return res.json();
}

/**
 * Gets multiple route options between two points from the backend.
 * @param {object} source - The starting point { lat, lon }.
 * @param {object} target - The ending point { lat, lon }.
 */
export async function getMultipleRoutes(source, target) {
  const res = await fetch(`${API}/route/multiple`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source, target }),
  });
  if (!res.ok) {
    throw new Error(`API request failed with status ${res.status}`);
  }
  return res.json();
}

export async function postChatMessage(message, routes, mileage) {
  const res = await fetch(`${API}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    // This creates an object with all the data, then stringifies it into JSON
    body: JSON.stringify({ 
      message: message, 
      routes: routes, 
      mileage: mileage 
    })
  });
  if (!res.ok) {
    throw new Error(`API request failed with status ${res.status}`);
  }
  return res.json();
}