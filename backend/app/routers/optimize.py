from fastapi import APIRouter
from app.schemas import OptimizeRequest, OptimizeResponse
from app.optimization.vrp import solve_vrp

# Define the API router for optimization-related endpoints
router = APIRouter(prefix="/optimize", tags=["optimize"])

# POST endpoint to handle optimization requests
@router.post("", response_model=OptimizeResponse)
async def optimize(req: OptimizeRequest):
    vehicles = [v.dict() for v in req.vehicles]
    stops = [s.dict() for s in req.stops]
    result = solve_vrp(vehicles, stops)
    return result

# The optimize endpoint takes a request with vehicles and stops, processes it using the solve_vrp function, and returns the optimized routes.