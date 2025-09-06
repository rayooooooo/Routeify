from fastapi import WebSocket
from typing import Set

# WebSocket manager to handle connections and broadcasting
class WSManager:

    # Initialize the WebSocket manager with an empty set of active connections
    def __init__(self):
        self.active: Set[WebSocket] = set()
    
    # Accept and register a new WebSocket connection
    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.add(ws)

    # Disconnect and unregister a WebSocket connection
    def disconnect(self, ws: WebSocket):
        self.active.discard(ws)

    # Broadcast a message to all active WebSocket connections
    async def broadcast(self, message: dict):
        for ws in list(self.active):
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(ws)

ws_manager = WSManager()
