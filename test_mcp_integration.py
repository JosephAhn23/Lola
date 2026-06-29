#!/usr/bin/env python3
"""
Test script for MCP integration (hotels and flights).

Run with: uv run test_mcp_integration.py
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mcp_integration import get_mcp_integration


async def main():
    print("\n" + "=" * 60)
    print("🧪 Testing MCP Integration (Hotels & Flights)")
    print("=" * 60 + "\n")

    mcp = get_mcp_integration()

    # Test 1: Hotel Search
    print("Test 1: Hotel Search")
    print("-" * 40)
    try:
        hotel_results = await mcp.search_hotels(
            location="New York, NY",
            check_in="2026-12-15",
            check_out="2026-12-20",
            guests=2
        )

        if hotel_results and "results" in hotel_results:
            print(f"✅ Found {len(hotel_results['results'])} hotels")
            for hotel in hotel_results['results'][:2]:
                print(f"   - {hotel['name']}: ${hotel['price_per_night']}/night ⭐ {hotel['rating']}")
        else:
            print("❌ No hotels found")
            return False
    except Exception as e:
        print(f"❌ Hotel search failed: {e}")
        return False

    print()

    # Test 2: Flight Search
    print("Test 2: Flight Search")
    print("-" * 40)
    try:
        flight_results = await mcp.search_flights(
            origin="JFK",
            destination="LHR",
            departure_date="2026-12-15",
            return_date="2026-12-20",
            passengers=1
        )

        if flight_results and "results" in flight_results:
            print(f"✅ Found {len(flight_results['results'])} flights")
            for flight in flight_results['results'][:2]:
                print(f"   - {flight['airline']}: {flight['departure_time']} → {flight['arrival_time']} (${flight['price']})")
        else:
            print("❌ No flights found")
            return False
    except Exception as e:
        print(f"❌ Flight search failed: {e}")
        return False

    print()

    # Test 3: One-way Flight Search
    print("Test 3: One-way Flight Search (NYC to London)")
    print("-" * 40)
    try:
        flight_results = await mcp.search_flights(
            origin="NYC",
            destination="LHR",
            departure_date="2026-12-15",
            passengers=2
        )

        if flight_results and "results" in flight_results:
            print(f"✅ Found {len(flight_results['results'])} one-way flights")
            for flight in flight_results['results'][:1]:
                print(f"   - {flight['airline']}: {flight['departure_time']} → {flight['arrival_time']}")
                print(f"     Duration: {flight['duration']}, Price: ${flight['price']}, Seats: {flight['seats_available']}")
        else:
            print("❌ No flights found")
            return False
    except Exception as e:
        print(f"❌ Flight search failed: {e}")
        return False

    print()

    # Test 4: Hotel Details
    print("Test 4: Hotel Details")
    print("-" * 40)
    try:
        hotel_client = mcp.hotel_client
        details = await hotel_client.get_hotel_details("hotel_1")

        if details:
            print(f"✅ Retrieved hotel details")
            print(f"   Address: {details.get('address')}")
            print(f"   Phone: {details.get('phone')}")
        else:
            print("❌ Could not retrieve hotel details")
            return False
    except Exception as e:
        print(f"❌ Hotel details failed: {e}")
        return False

    print()

    # Test 5: Flight Details
    print("Test 5: Flight Details")
    print("-" * 40)
    try:
        flight_client = mcp.flight_client
        details = await flight_client.get_flight_details("FL001")

        if details:
            print(f"✅ Retrieved flight details")
            print(f"   Aircraft: {details.get('aircraft')}")
            print(f"   Baggage: {details.get('baggage_allowance')}")
        else:
            print("❌ Could not retrieve flight details")
            return False
    except Exception as e:
        print(f"❌ Flight details failed: {e}")
        return False

    print()
    print("=" * 60)
    print("✅ ALL MCP INTEGRATION TESTS PASSED!")
    print("=" * 60)
    print("\n🚀 Ready to integrate with Gradio app\n")
    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
