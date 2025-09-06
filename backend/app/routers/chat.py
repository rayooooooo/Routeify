# fastapi is a fast web framework for building APIs.
# It is used here to create an API router for chat functionalities.
from fastapi import APIRouter
# Pydantic is used with FastAPI for data validation and serialization.
from pydantic import BaseModel
from typing import List, Dict, Any
from app.ai.gemini_chat import get_chat_response


# Define the API router for chat-related endpoints
router = APIRouter(prefix="/chat", tags=["chat"])


# Request and Response models for the chat endpoint
class ChatRequest(BaseModel):
    message: str
    routes: List[Dict[str, Any]]
    mileage: float


# Response model
class ChatResponse(BaseModel):
    reply: str


# POST endpoint to handle chat messages
@router.post("", response_model=ChatResponse)
async def handle_chat(req: ChatRequest):
    # Pass all context (message, routes, mileage) to the Gemini function
    reply = await get_chat_response(req.message, req.routes, req.mileage)
    return {"reply": reply}