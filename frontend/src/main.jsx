import React from 'react'
// The following import is the fix to ensure React 18 rendering
import { createRoot } from 'react-dom/client'
// Import the main App component
import App from './App'
// Import Leaflet CSS for map styling
import 'leaflet/dist/leaflet.css'

// Use createRoot for React 18
createRoot(document.getElementById('root')).render(<App />)
