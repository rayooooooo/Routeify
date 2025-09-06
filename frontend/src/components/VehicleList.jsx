import React from 'react'

// Displays a list of vehicles with their IDs, coordinates, and speeds
export default function VehicleList({ vehicles }) {
  return (
    <div>
      <h3>Live Vehicles</h3>
      <ul>
        {vehicles.map(v => (
          <li key={v.vehicle_id}>
            #{v.vehicle_id} — {v.lat.toFixed(4)}, {v.lon.toFixed(4)} {v.speed_kph ? `(${v.speed_kph} kph)` : ''}
          </li>
        ))}
      </ul>
    </div>
  )
}
