from fastapi import FastAPI, WebSocket, WebSocketDisconnect
# CORS (Cross-Origin Resource Sharing) middleware
# allows your API to be accessed from different domains
from fastapi.middleware.cors import CORSMiddleware
# For asynchronous operations
import asyncio
from app.routers import routes, optimize, vehicles, chat

from app.routers import routes, optimize, vehicles
from app.tracking.websocket import ws_manager
from app.tracking.mqtt_consumer import start_mqtt_thread
from app.routing.osm_graph import load_graph
from app.routing.shortest_path import shortest_path
from app.routers import chat

# Initialize FastAPI application
app = FastAPI(title="GenAI Transport & Routing API")

# Load the routing graph on startup
@app.on_event("startup")
async def startup_event():
    print("--- STARTUP EVENT: BEGINNING GRAPH LOAD ---")
    load_graph()
    print("--- STARTUP EVENT: GRAPH LOADING COMPLETE. SERVER READY. ---")

# Configure CORS middleware to allow requests from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers for different API endpoints
app.include_router(routes.router)
app.include_router(optimize.router)
app.include_router(vehicles.router)
app.include_router(chat.router)

# Existing WebSocket endpoint for tracking
@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    # Accept the WebSocket connection
    await ws_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except Exception:
        ws_manager.disconnect(ws)

# New WebSocket endpoint for vehicle simulation
@app.websocket("/ws/simulate_vehicle")
async def simulate_vehicle(websocket: WebSocket):
    await websocket.accept()
    try:
        # Receive start and end coordinates from the client
        data = await websocket.receive_json()
        start = data.get("start")  
        end = data.get("end")      
        speed = data.get("speed", 10) 

        # Calculate the shortest path
        route_coords, total_distance, total_time, total_cost = shortest_path(
            start["lat"], start["lon"], end["lat"], end["lon"]
        )

        # If no route found, notify the client and close the connection 
        if not route_coords:
            await websocket.send_json({"error": "No route found"})
            await websocket.close()
            return

        # Simulate movement along the route
        for idx, coord in enumerate(route_coords):
            await websocket.send_json({
                "position": {"lat": coord[0], "lon": coord[1]},
                "step": idx,
                "total_steps": len(route_coords),
                "cost": total_cost
            })
            await asyncio.sleep(1)  # 1 second per step; adjustment according to speed 

        # Notify the client that the vehicle has arrived
        await websocket.send_json({"status": "arrived"})
        await websocket.close()

    
    except WebSocketDisconnect:
        print("Client disconnected from simulation.")
    except Exception as e:
        print(f"An error occurred in simulate_vehicle: {e}")
        await websocket.send_json({"error": str(e)})
        await websocket.close()


start_mqtt_thread()
