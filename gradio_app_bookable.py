"""
Enhanced Gradio app with real hotel and flight booking capabilities via MCP.

Features:
- Hotel search with Gondola MCP
- Flight search with letsfg-mcp
- Structured results cards
- Real-time booking (mocked)

Run with: uv run gradio_app_bookable.py
"""

import os
import sys
import asyncio
import gradio as gr
from pathlib import Path
from typing import List, Tuple
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from agent import TravelAgent
from mcp_integration import get_mcp_integration


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def format_hotel_card(hotel: dict) -> str:
    """Format a hotel result as an HTML card."""
    return f"""
    <div class="result-card hotel-card">
        <div class="card-header">
            <h3>{hotel.get('name', 'Hotel')}</h3>
            <div class="rating">⭐ {hotel.get('rating', 'N/A')}</div>
        </div>
        <div class="card-location">{hotel.get('location', 'Location unknown')}</div>
        <div class="card-price">${hotel.get('price_per_night', 0):.2f} per night</div>
        <div class="card-amenities">
            <strong>Amenities:</strong> {', '.join(hotel.get('amenities', [])[:3])}
        </div>
        <div class="card-actions">
            <button class="btn-book">View Details</button>
            <button class="btn-book">Book Now</button>
        </div>
    </div>
    """


def format_flight_card(flight: dict) -> str:
    """Format a flight result as an HTML card."""
    return f"""
    <div class="result-card flight-card">
        <div class="card-header">
            <h3>{flight.get('airline', 'Airline')}</h3>
            <div class="price">${flight.get('price', 0):.2f}</div>
        </div>
        <div class="flight-times">
            <div class="flight-time">
                <strong>Depart:</strong> {flight.get('departure_time', 'N/A')}
            </div>
            <div class="flight-duration">
                {flight.get('duration', 'N/A')}
            </div>
            <div class="flight-time">
                <strong>Arrive:</strong> {flight.get('arrival_time', 'N/A')}
            </div>
        </div>
        <div class="card-seats">
            <strong>Seats Available:</strong> {flight.get('seats_available', 0)}
        </div>
        <div class="card-actions">
            <button class="btn-book">View Details</button>
            <button class="btn-book">Book Flight</button>
        </div>
    </div>
    """


# ============================================================================
# ENHANCED TRAVEL AGENT WITH UI
# ============================================================================

class BookableTravelAgentUI:
    """Gradio UI for bookable travel agent with hotels and flights."""

    def __init__(self):
        """Initialize the agent and MCP integration."""
        self.config = get_config()
        self.agent = TravelAgent(self.config)
        self.mcp = get_mcp_integration()
        self.chat_history: List[Tuple[str, str]] = []

    async def initialize(self):
        """Initialize seed data."""
        await self.agent.initialize_seed_data()

    async def chat(self, message: str, user_id: str = "default") -> Tuple[str, str]:
        """Send a message and get response."""
        full_response = ""
        events_html = ""

        try:
            async for text_chunk, event in self.agent.stream_chat_turn_with_events(user_id, message):
                full_response = text_chunk
                if event:
                    event_type = event.get("type", "")
                    event_html = event.get("html", "")
                    events_html += event_html

            return full_response, events_html

        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            return error_msg, f"<div class='error'>{error_msg}</div>"

    async def search_hotels_ui(
        self,
        location: str,
        check_in: str,
        check_out: str,
        guests: int,
    ) -> str:
        """Search hotels and return formatted cards."""
        try:
            results = await self.mcp.search_hotels(location, check_in, check_out, guests)

            if not results or not results.get("results"):
                return "<p>❌ No hotels found. Try different dates or location.</p>"

            html = f"<div class='search-results'>"
            html += f"<h3>🏨 Hotels in {location}</h3>"
            html += f"<p>{check_in} to {check_out} • {guests} guest(s)</p>"

            for hotel in results["results"]:
                html += format_hotel_card(hotel)

            html += "</div>"
            return html

        except Exception as e:
            return f"<p>❌ Hotel search error: {str(e)}</p>"

    async def search_flights_ui(
        self,
        origin: str,
        destination: str,
        departure_date: str,
        return_date: str = "",
        passengers: int = 1,
    ) -> str:
        """Search flights and return formatted cards."""
        try:
            return_date_param = return_date if return_date else None

            results = await self.mcp.search_flights(
                origin, destination, departure_date, return_date_param, passengers
            )

            if not results or not results.get("results"):
                return "<p>❌ No flights found. Try different dates or airports.</p>"

            trip_type = "Round-trip" if return_date else "One-way"
            html = f"<div class='search-results'>"
            html += f"<h3>✈️ {trip_type} Flights</h3>"
            html += f"<p>{origin} → {destination} • {departure_date}"
            if return_date:
                html += f" to {return_date}"
            html += f" • {passengers} passenger(s)</p>"

            for flight in results["results"]:
                html += format_flight_card(flight)

            html += "</div>"
            return html

        except Exception as e:
            return f"<p>❌ Flight search error: {str(e)}</p>"


# ============================================================================
# GRADIO INTERFACE
# ============================================================================

def build_ui(ui: BookableTravelAgentUI):
    """Build the Gradio interface."""

    with gr.Blocks(title="AI Travel Concierge (Bookable)", theme=gr.themes.Soft(), css="""
    .result-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
        background: #f9f9f9;
    }

    .hotel-card {
        border-left: 4px solid #4CAF50;
    }

    .flight-card {
        border-left: 4px solid #2196F3;
    }

    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }

    .card-header h3 {
        margin: 0;
        font-size: 18px;
    }

    .rating, .price {
        font-weight: bold;
        color: #ff9800;
    }

    .card-location, .card-seats {
        font-size: 14px;
        color: #666;
        margin: 4px 0;
    }

    .card-amenities {
        font-size: 13px;
        margin: 8px 0;
        color: #555;
    }

    .card-price {
        font-size: 16px;
        font-weight: bold;
        color: #2196F3;
        margin: 8px 0;
    }

    .flight-times {
        display: flex;
        align-items: center;
        justify-content: space-around;
        margin: 12px 0;
        padding: 8px;
        background: white;
        border-radius: 4px;
    }

    .flight-time {
        text-align: center;
        font-size: 14px;
    }

    .flight-duration {
        text-align: center;
        font-weight: bold;
        color: #666;
    }

    .card-actions {
        display: flex;
        gap: 8px;
        margin-top: 12px;
    }

    .btn-book {
        flex: 1;
        padding: 8px 12px;
        background: #2196F3;
        color: white;
        border: none;
        border-radius: 4px;
        cursor: pointer;
        font-weight: bold;
    }

    .btn-book:hover {
        background: #0b7dda;
    }

    .search-results {
        margin: 16px 0;
    }

    .search-results h3 {
        margin: 16px 0 8px 0;
        color: #333;
    }

    .search-results p {
        margin: 4px 0 12px 0;
        font-size: 13px;
        color: #666;
    }

    .error {
        padding: 12px;
        background: #ffebee;
        color: #c62828;
        border-radius: 4px;
        margin: 8px 0;
    }
    """) as demo:

        gr.HTML("""
            <div style="text-align: center; margin: 20px;">
                <h1 style="color: #2196F3;">🌍 AI Travel Concierge + Bookable Hotels & Flights</h1>
                <p style="color: #8A99A0;">Powered by Gondola (Hotels) + letsfg-mcp (Flights)</p>
                <p style="color: #8A99A0; font-size: 12px;">Real-time availability • No external bookings required</p>
            </div>
        """)

        with gr.Tabs():
            # Tab 1: Chat Interface
            with gr.TabItem("💬 Chat", id="chat"):
                with gr.Row():
                    with gr.Column():
                        chatbot = gr.Chatbot(
                            label="Travel Assistant",
                            height=400,
                            show_copy_button=True
                        )

                        msg = gr.Textbox(
                            label="Ask about travel...",
                            placeholder="Plan a trip to Paris, find flights to London, search hotels in Tokyo...",
                            lines=2
                        )

                        with gr.Row():
                            submit_btn = gr.Button("📤 Send", scale=2)
                            clear_btn = gr.Button("🗑️ Clear", scale=1)

                    with gr.Column():
                        events_display = gr.HTML(
                            label="Live Events",
                            value="<p style='color:#999;'>Events will appear here...</p>"
                        )

            # Tab 2: Quick Hotel Search
            with gr.TabItem("🏨 Hotels", id="hotels"):
                with gr.Column():
                    with gr.Row():
                        hotel_location = gr.Textbox(
                            label="Location",
                            placeholder="e.g., New York, NY",
                            value="New York, NY"
                        )
                        hotel_guests = gr.Slider(
                            label="Guests",
                            minimum=1,
                            maximum=6,
                            step=1,
                            value=1
                        )

                    with gr.Row():
                        hotel_checkin = gr.Textbox(
                            label="Check-in (YYYY-MM-DD)",
                            placeholder="2026-12-15",
                            value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                        )
                        hotel_checkout = gr.Textbox(
                            label="Check-out (YYYY-MM-DD)",
                            placeholder="2026-12-20",
                            value=(datetime.now() + timedelta(days=12)).strftime("%Y-%m-%d")
                        )

                    hotel_search_btn = gr.Button("🔍 Search Hotels", size="lg")
                    hotel_results = gr.HTML(label="Results")

            # Tab 3: Quick Flight Search
            with gr.TabItem("✈️ Flights", id="flights"):
                with gr.Column():
                    with gr.Row():
                        flight_origin = gr.Textbox(
                            label="From (Airport Code)",
                            placeholder="e.g., JFK",
                            value="JFK"
                        )
                        flight_dest = gr.Textbox(
                            label="To (Airport Code)",
                            placeholder="e.g., LHR",
                            value="LHR"
                        )

                    with gr.Row():
                        flight_depart = gr.Textbox(
                            label="Departure (YYYY-MM-DD)",
                            placeholder="2026-12-15",
                            value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                        )
                        flight_return = gr.Textbox(
                            label="Return (YYYY-MM-DD, leave blank for one-way)",
                            placeholder="2026-12-20",
                            value=(datetime.now() + timedelta(days=12)).strftime("%Y-%m-%d")
                        )

                    with gr.Row():
                        flight_passengers = gr.Slider(
                            label="Passengers",
                            minimum=1,
                            maximum=9,
                            step=1,
                            value=1
                        )

                    flight_search_btn = gr.Button("🔍 Search Flights", size="lg")
                    flight_results = gr.HTML(label="Results")

        # Chat handlers
        async def chat_handler(message, history):
            if not message.strip():
                return history, events_display.value

            history = history + [[message, None]]
            response, events = await ui.chat(message)
            history[-1][1] = response

            return history, events

        msg.submit(chat_handler, [msg, chatbot], [chatbot, events_display])
        submit_btn.click(chat_handler, [msg, chatbot], [chatbot, events_display])

        def clear_handler():
            return [], "<p style='color:#999;'>Events will appear here...</p>"

        clear_btn.click(clear_handler, outputs=[chatbot, events_display])

        # Hotel search handler
        async def hotel_search_handler(location, check_in, check_out, guests):
            return await ui.search_hotels_ui(location, check_in, check_out, int(guests))

        hotel_search_btn.click(
            hotel_search_handler,
            [hotel_location, hotel_checkin, hotel_checkout, hotel_guests],
            hotel_results
        )

        # Flight search handler
        async def flight_search_handler(origin, dest, depart, return_date, passengers):
            return await ui.search_flights_ui(origin, dest, depart, return_date, int(passengers))

        flight_search_btn.click(
            flight_search_handler,
            [flight_origin, flight_dest, flight_depart, flight_return, flight_passengers],
            flight_results
        )

        return demo


async def main():
    """Main entry point."""
    print("\n" + "=" * 60)
    print("🚀 Starting AI Travel Concierge (Bookable)")
    print("=" * 60)

    ui = BookableTravelAgentUI()

    print("\n🌱 Initializing seed data...")
    await ui.initialize()

    print("✅ All systems ready!")
    print("📖 Open http://localhost:7860 in your browser\n")

    demo = build_ui(ui)
    demo.queue().launch(
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True,
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
        sys.exit(0)
