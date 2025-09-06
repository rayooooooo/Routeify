import google.generativeai as genai
from app.config import settings
from typing import List, Dict, Any
import re



# Configuration of the Gemini API
genai.configure(api_key=settings.gemini_api_key)
model = genai.GenerativeModel('gemini-1.5-flash')



"""
Analyzes user's fuel query against the longest route and gets a response from Gemini.
"""
async def get_chat_response(message: str, routes: List[Dict[str, Any]], mileage: float) -> str:
   
    # 1. Finding the longest route 
    if not routes:
        return "Please calculate a route first, then I can check your fuel."

    longest_route = max(routes, key=lambda r: r.get('distance_m', 0))
    longest_distance_km = longest_route.get('distance_m', 0) / 1000



    # 2. Parsing the fuel amount (petrol left) from the user's message
    fuel_left = 0.0
    # Using regex to find a number in the user's message
    match = re.search(r'(\d+\.?\d*|\.\d+)', message)
    if match:
        fuel_left = float(match.group(1))



    # 3. Performing the fuel sufficiency calculation
    max_travel_distance_km = fuel_left * mileage if mileage > 0 else 0
    is_sufficient = max_travel_distance_km >= longest_distance_km
    fuel_needed = longest_distance_km / mileage if mileage > 0 else float('inf')
    


    # 4. Constructing a prompt for the Gemini API
    prompt = f"""
    You are a helpful transport logistics assistant. A user wants to know if they have enough fuel for their journey.
    Analyze the following data and provide a conversational, helpful response.

    CONTEXT:
    - Fuel available in vehicle: {fuel_left:.2f} litres.
    - Vehicle's mileage: {mileage:.2f} km per litre.
    - The longest possible route the driver might take is {longest_distance_km:.2f} km.
    - With the available fuel, the vehicle can travel a maximum of {max_travel_distance_km:.2f} km.
    - Fuel required for the longest route: {fuel_needed:.2f} litres.
    - Is the fuel sufficient for the longest route? {'Yes' if is_sufficient else 'No'}.

    USER'S MESSAGE:
    "{message}"

    YOUR TASK:
    Based on the context, provide a clear and friendly answer to the user.
    - If you cannot determine the fuel amount from the user's message (i.e., fuel_left is 0), politely ask the user to specify how much fuel they have in litres.
    - If the fuel is sufficient, confirm it reassuringly and mention how much fuel might be left over after the longest journey.
    - If the fuel is NOT sufficient, issue a clear but friendly warning. State how much more fuel is needed and strongly advise the driver to refuel before starting.
    """
    
    try:
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return "Sorry, I'm having trouble connecting to my brain right now. Please try again."