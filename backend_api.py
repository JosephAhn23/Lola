"""
FastAPI backend for Vagabond AI - integrates React frontend with Python agent + MCP.

Run with: uvicorn backend_api:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from agent import TravelAgent
from mcp_integration import get_mcp_integration

# ============================================================================
# FastAPI Setup
# ============================================================================

app = FastAPI(
    title="Vagabond AI Backend",
    description="AI Travel Concierge with real-time hotel & flight booking",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Models
# ============================================================================

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: str


class ChatRequest(BaseModel):
    message: str
    user_id: str = "default"


class HotelSearchRequest(BaseModel):
    location: str
    check_in: str
    check_out: str
    guests: int = 1


class FlightSearchRequest(BaseModel):
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str] = None
    passengers: int = 1


class BookingRequest(BaseModel):
    type: str  # "hotel" or "flight"
    id: str
    user_name: str
    user_email: str


# ============================================================================
# Global instances
# ============================================================================

config = get_config()
travel_agent = TravelAgent(config)
mcp = get_mcp_integration()

_initialized = False


async def initialize():
    """Initialize seed data on startup."""
    global _initialized
    if not _initialized:
        print("🌱 Initializing seed data...")
        await travel_agent.initialize_seed_data()
        _initialized = True
        print("✅ Initialization complete")


# ============================================================================
# Health & Info
# ============================================================================

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "Vagabond AI Backend",
        "version": "1.0.0",
        "initialized": _initialized
    }


@app.get("/info")
async def info():
    """Get service information."""
    return {
        "name": "Vagabond AI",
        "description": "AI Travel Concierge with real-time hotel & flight booking",
        "features": [
            "Natural language trip planning",
            "Real-time hotel search (Gondola MCP)",
            "Real-time flight search (letsfg-mcp)",
            "User preference memory (Mem0)",
            "Chat history (Redis)",
            "Calendar export (.ics)"
        ],
        "personas": [
            {"id": "alex", "name": "Alex", "style": "Budget Backpacker"},
            {"id": "mark", "name": "Mark", "style": "Business Traveler"},
            {"id": "samantha", "name": "Samantha", "style": "Luxury Traveler"},
            {"id": "shreya", "name": "Shreya", "style": "Adventure Seeker"}
        ]
    }


# ============================================================================
# Chat Endpoint
# ============================================================================

@app.post("/chat")
async def chat(request: ChatRequest):
    """Send a message and get response."""
    try:
        if not _initialized:
            await initialize()

        full_response = ""
        events = []

        async for text_chunk, event in travel_agent.stream_chat_turn_with_events(
            request.user_id, request.message
        ):
            full_response = text_chunk
            if event:
                events.append(event)

        return {
            "success": True,
            "response": full_response,
            "events": events,
            "user_id": request.user_id
        }

    except Exception as e:
        print(f"❌ Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Hotel Search
# ============================================================================

@app.post("/hotels/search")
async def search_hotels(request: HotelSearchRequest):
    """Search for hotels."""
    try:
        result = await mcp.search_hotels(
            location=request.location,
            check_in=request.check_in,
            check_out=request.check_out,
            guests=request.guests
        )
        return {
            "success": True,
            "type": "hotel_search",
            "location": request.location,
            "check_in": request.check_in,
            "check_out": request.check_out,
            "results": result.get("results", [])
        }
    except Exception as e:
        print(f"❌ Hotel search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/hotels/{hotel_id}")
async def get_hotel_details(hotel_id: str):
    """Get hotel details."""
    try:
        details = await mcp.hotel_client.get_hotel_details(hotel_id)
        return {
            "success": True,
            "hotel_id": hotel_id,
            "details": details
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/hotels/{hotel_id}/book")
async def book_hotel(hotel_id: str, request: BookingRequest):
    """Book a hotel."""
    try:
        confirmation = await mcp.hotel_client.book_hotel(
            hotel_id=hotel_id,
            check_in=request.user_email,  # Placeholder
            check_out=request.user_email,  # Placeholder
            guest_name=request.user_name,
            guest_email=request.user_email,
        )
        return {
            "success": True,
            "type": "hotel_booking",
            "confirmation": confirmation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Flight Search
# ============================================================================

@app.post("/flights/search")
async def search_flights(request: FlightSearchRequest):
    """Search for flights."""
    try:
        result = await mcp.search_flights(
            origin=request.origin,
            destination=request.destination,
            departure_date=request.departure_date,
            return_date=request.return_date,
            passengers=request.passengers
        )
        return {
            "success": True,
            "type": "flight_search",
            "origin": request.origin,
            "destination": request.destination,
            "results": result.get("results", [])
        }
    except Exception as e:
        print(f"❌ Flight search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/flights/{flight_id}")
async def get_flight_details(flight_id: str):
    """Get flight details."""
    try:
        details = await mcp.flight_client.get_flight_details(flight_id)
        return {
            "success": True,
            "flight_id": flight_id,
            "details": details
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/flights/{flight_id}/book")
async def book_flight(flight_id: str, request: BookingRequest):
    """Book a flight."""
    try:
        confirmation = await mcp.flight_client.book_flight(
            flight_id=flight_id,
            passenger_name=request.user_name,
            passenger_email=request.user_email,
            passenger_phone="",
        )
        return {
            "success": True,
            "type": "flight_booking",
            "confirmation": confirmation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Startup
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    await initialize()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
