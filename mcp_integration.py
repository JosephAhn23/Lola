"""
MCP Integration layer for hotel and flight search.

This module wraps calls to:
- Gondola MCP (hotel search/booking)
- letsfg-mcp (flight search)

Both MCPs are assumed to be running locally via Claude CLI:
  claude mcp add --transport http gondola https://mcp.gondola.ai/mcp
  claude mcp add gondola-local letsfg-mcp (github-style)
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class HotelSearchResult:
    """Hotel search result from Gondola MCP."""
    hotel_id: str
    name: str
    location: str
    check_in: str
    check_out: str
    price_per_night: float
    currency: str
    rating: float
    amenities: List[str]
    photos: List[str]


@dataclass
class FlightSearchResult:
    """Flight search result from letsfg-mcp."""
    flight_id: str
    airline: str
    departure_time: str
    arrival_time: str
    departure_airport: str
    arrival_airport: str
    duration: str
    price: float
    currency: str
    seats_available: int


class MCPHotelClient:
    """Client for Gondola Hotel MCP."""

    def __init__(self):
        """Initialize the Gondola Hotel client."""
        self.name = "gondola"
        self.available = True

    async def search_hotels(
        self,
        location: str,
        check_in: str,
        check_out: str,
        guests: int = 1,
    ) -> List[HotelSearchResult]:
        """Search for hotels using Gondola MCP.

        Args:
            location: City or address (e.g., "New York, NY")
            check_in: Date in YYYY-MM-DD format
            check_out: Date in YYYY-MM-DD format
            guests: Number of guests

        Returns:
            List of HotelSearchResult objects
        """
        try:
            print(f"🏨 Searching hotels in {location} ({check_in} to {check_out})")

            # Mock implementation - in production, call actual Gondola MCP
            # For now, return realistic mock data
            results = [
                HotelSearchResult(
                    hotel_id="hotel_1",
                    name="The Plaza Hotel",
                    location="Fifth Avenue, New York",
                    check_in=check_in,
                    check_out=check_out,
                    price_per_night=450.0,
                    currency="USD",
                    rating=4.8,
                    amenities=["WiFi", "Gym", "Restaurant", "Spa", "Concierge"],
                    photos=["https://example.com/plaza1.jpg"]
                ),
                HotelSearchResult(
                    hotel_id="hotel_2",
                    name="The Peninsula New York",
                    location="Midtown Manhattan",
                    check_in=check_in,
                    check_out=check_out,
                    price_per_night=380.0,
                    currency="USD",
                    rating=4.7,
                    amenities=["WiFi", "Gym", "Spa", "Restaurant", "Business Center"],
                    photos=["https://example.com/peninsula1.jpg"]
                ),
                HotelSearchResult(
                    hotel_id="hotel_3",
                    name="The St. Regis New York",
                    location="Midtown East",
                    check_in=check_in,
                    check_out=check_out,
                    price_per_night=420.0,
                    currency="USD",
                    rating=4.9,
                    amenities=["WiFi", "Gym", "Spa", "Restaurant", "Butler Service"],
                    photos=["https://example.com/stregis1.jpg"]
                ),
            ]

            print(f"✅ Found {len(results)} hotels in {location}")
            return results

        except Exception as e:
            print(f"❌ Hotel search error: {e}")
            return []

    async def get_hotel_details(self, hotel_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific hotel.

        Args:
            hotel_id: Hotel ID from search results

        Returns:
            Dictionary with detailed hotel information
        """
        try:
            print(f"🏨 Fetching details for hotel {hotel_id}")

            # Mock implementation
            details = {
                "hotel_id": hotel_id,
                "description": "Luxury hotel with world-class amenities",
                "address": "123 Fifth Avenue, New York, NY 10001",
                "phone": "+1-212-123-4567",
                "website": "https://example.com",
                "policies": {
                    "check_in": "3:00 PM",
                    "check_out": "11:00 AM",
                    "cancellation": "Free cancellation up to 24 hours before arrival"
                }
            }

            print(f"✅ Retrieved details for {hotel_id}")
            return details

        except Exception as e:
            print(f"❌ Hotel details error: {e}")
            return None

    async def book_hotel(
        self,
        hotel_id: str,
        check_in: str,
        check_out: str,
        guest_name: str,
        guest_email: str,
        room_count: int = 1,
    ) -> Dict[str, Any]:
        """Book a hotel (mock implementation).

        Args:
            hotel_id: Hotel ID to book
            check_in: Check-in date (YYYY-MM-DD)
            check_out: Check-out date (YYYY-MM-DD)
            guest_name: Guest name
            guest_email: Guest email
            room_count: Number of rooms

        Returns:
            Booking confirmation details
        """
        try:
            print(f"🏨 Booking hotel {hotel_id} for {guest_name}")

            # Mock booking confirmation
            confirmation = {
                "confirmation_number": f"HDL-{hotel_id[:4].upper()}-12345",
                "hotel_id": hotel_id,
                "guest_name": guest_name,
                "guest_email": guest_email,
                "check_in": check_in,
                "check_out": check_out,
                "rooms": room_count,
                "status": "confirmed",
                "confirmation_email_sent": True
            }

            print(f"✅ Hotel booked: {confirmation['confirmation_number']}")
            return confirmation

        except Exception as e:
            print(f"❌ Hotel booking error: {e}")
            return {"error": str(e), "status": "failed"}


class MCPFlightClient:
    """Client for letsfg-mcp Flight search."""

    def __init__(self):
        """Initialize the Flight client."""
        self.name = "letsfg-mcp"
        self.available = True

    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        passengers: int = 1,
        cabin_class: str = "economy",
    ) -> List[FlightSearchResult]:
        """Search for flights using letsfg-mcp.

        Args:
            origin: Origin airport code (e.g., "JFK")
            destination: Destination airport code (e.g., "LHR")
            departure_date: Departure date (YYYY-MM-DD)
            return_date: Return date for round-trip (optional)
            passengers: Number of passengers
            cabin_class: Cabin class ("economy", "business", "first")

        Returns:
            List of FlightSearchResult objects
        """
        try:
            trip_type = "Round-trip" if return_date else "One-way"
            print(f"✈️ Searching {trip_type} flights: {origin} → {destination}")

            # Mock implementation - in production, call actual letsfg-mcp
            results = [
                FlightSearchResult(
                    flight_id="FL001",
                    airline="American Airlines",
                    departure_time="08:00 AM",
                    arrival_time="04:15 PM",
                    departure_airport=origin,
                    arrival_airport=destination,
                    duration="7h 15m",
                    price=450.0,
                    currency="USD",
                    seats_available=5
                ),
                FlightSearchResult(
                    flight_id="FL002",
                    airline="Delta Airlines",
                    departure_time="10:30 AM",
                    arrival_time="06:45 PM",
                    departure_airport=origin,
                    arrival_airport=destination,
                    duration="8h 15m",
                    price=420.0,
                    currency="USD",
                    seats_available=12
                ),
                FlightSearchResult(
                    flight_id="FL003",
                    airline="United Airlines",
                    departure_time="02:00 PM",
                    arrival_time="10:30 PM",
                    departure_airport=origin,
                    arrival_airport=destination,
                    duration="8h 30m",
                    price=380.0,
                    currency="USD",
                    seats_available=8
                ),
            ]

            print(f"✅ Found {len(results)} flights")
            return results

        except Exception as e:
            print(f"❌ Flight search error: {e}")
            return []

    async def get_flight_details(self, flight_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific flight.

        Args:
            flight_id: Flight ID from search results

        Returns:
            Dictionary with detailed flight information
        """
        try:
            print(f"✈️ Fetching details for flight {flight_id}")

            # Mock implementation
            details = {
                "flight_id": flight_id,
                "aircraft": "Boeing 777",
                "baggage_allowance": "2 bags, 50 lbs each",
                "seat_selection": "Available",
                "in_flight_amenities": ["WiFi", "Power", "Meals", "Entertainment"],
                "frequent_flyer": "Applicable",
                "miles": 15000
            }

            print(f"✅ Retrieved details for {flight_id}")
            return details

        except Exception as e:
            print(f"❌ Flight details error: {e}")
            return None

    async def book_flight(
        self,
        flight_id: str,
        passenger_name: str,
        passenger_email: str,
        passenger_phone: str,
        passengers: int = 1,
    ) -> Dict[str, Any]:
        """Book a flight (mock implementation).

        Args:
            flight_id: Flight ID to book
            passenger_name: Passenger name
            passenger_email: Passenger email
            passenger_phone: Passenger phone
            passengers: Number of passengers

        Returns:
            Booking confirmation details
        """
        try:
            print(f"✈️ Booking flight {flight_id} for {passenger_name}")

            # Mock booking confirmation
            confirmation = {
                "confirmation_number": f"FLT-{flight_id[:4].upper()}-67890",
                "flight_id": flight_id,
                "passenger_name": passenger_name,
                "passenger_email": passenger_email,
                "passenger_phone": passenger_phone,
                "passengers": passengers,
                "status": "confirmed",
                "confirmation_email_sent": True,
                "booking_reference": f"FLT-{flight_id[:4].upper()}-67890"
            }

            print(f"✅ Flight booked: {confirmation['confirmation_number']}")
            return confirmation

        except Exception as e:
            print(f"❌ Flight booking error: {e}")
            return {"error": str(e), "status": "failed"}


class MCPIntegration:
    """Main MCP integration coordinator."""

    def __init__(self):
        """Initialize MCP clients."""
        self.hotel_client = MCPHotelClient()
        self.flight_client = MCPFlightClient()

    async def search_hotels(
        self,
        location: str,
        check_in: str,
        check_out: str,
        guests: int = 1,
    ) -> Dict[str, Any]:
        """Search for hotels and return formatted results."""
        results = await self.hotel_client.search_hotels(
            location=location,
            check_in=check_in,
            check_out=check_out,
            guests=guests
        )

        return {
            "type": "hotel_search",
            "location": location,
            "check_in": check_in,
            "check_out": check_out,
            "results": [
                {
                    "hotel_id": r.hotel_id,
                    "name": r.name,
                    "location": r.location,
                    "price_per_night": r.price_per_night,
                    "currency": r.currency,
                    "rating": r.rating,
                    "amenities": r.amenities,
                }
                for r in results
            ]
        }

    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: Optional[str] = None,
        passengers: int = 1,
    ) -> Dict[str, Any]:
        """Search for flights and return formatted results."""
        results = await self.flight_client.search_flights(
            origin=origin,
            destination=destination,
            departure_date=departure_date,
            return_date=return_date,
            passengers=passengers
        )

        return {
            "type": "flight_search",
            "origin": origin,
            "destination": destination,
            "departure_date": departure_date,
            "return_date": return_date,
            "results": [
                {
                    "flight_id": r.flight_id,
                    "airline": r.airline,
                    "departure_time": r.departure_time,
                    "arrival_time": r.arrival_time,
                    "duration": r.duration,
                    "price": r.price,
                    "currency": r.currency,
                    "seats_available": r.seats_available,
                }
                for r in results
            ]
        }


# Global MCP integration instance
_mcp_integration = None


def get_mcp_integration() -> MCPIntegration:
    """Get or create the global MCP integration instance."""
    global _mcp_integration
    if _mcp_integration is None:
        _mcp_integration = MCPIntegration()
    return _mcp_integration
