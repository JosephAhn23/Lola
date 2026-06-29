"""
Transform to Travel App - Modern Gradio UI matching Figma design.

Combines beautiful UI with full booking functionality via MCP.
"""

import os
import sys
import asyncio
import gradio as gr
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))

from config import get_config
from agent import TravelAgent
from mcp_integration import get_mcp_integration


class TransformTravelApp:
    """Transform to Travel App with Figma design."""

    def __init__(self):
        self.config = get_config()
        self.agent = TravelAgent(self.config)
        self.mcp = get_mcp_integration()

    async def initialize(self):
        await self.agent.initialize_seed_data()

    async def chat(self, message: str, user_id: str = "default"):
        full_response = ""
        try:
            async for text_chunk, _ in self.agent.stream_chat_turn_with_events(user_id, message):
                full_response = text_chunk
            return full_response
        except Exception as e:
            return f"❌ Error: {str(e)}"

    async def search_hotels_ui(self, location, check_in, check_out, guests):
        try:
            results = await self.mcp.search_hotels(location, check_in, check_out, int(guests))
            if not results.get("results"):
                return "<div style='padding:20px;text-align:center;color:#999;'>No hotels found</div>"

            html = f"""
            <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px;">
            """
            for hotel in results["results"]:
                html += f"""
                <div style="border:1px solid #e0e0e0;border-radius:12px;overflow:hidden;background:#fff;transition:all 0.3s;box-shadow:0 1px 3px rgba(0,0,0,0.1);hover:box-shadow:0 8px 24px rgba(0,0,0,0.15);">
                    <div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);height:150px;display:flex;align-items:center;justify-content:center;color:white;font-weight:bold;font-size:18px;">
                        {hotel['location'][:20]}
                    </div>
                    <div style="padding:20px;">
                        <h3 style="margin:0 0 8px 0;font-size:18px;font-weight:600;">{hotel['name']}</h3>
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
                            <span style="color:#ff9800;font-weight:bold;">⭐ {hotel['rating']}</span>
                            <span style="font-size:20px;font-weight:bold;color:#667eea;">${hotel['price_per_night']:.0f}</span>
                        </div>
                        <p style="margin:8px 0;font-size:13px;color:#666;">Amenities: {', '.join(hotel.get('amenities', [])[:2])}</p>
                        <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:12px;">
                            <button style="padding:10px;background:#667eea;color:white;border:none;border-radius:6px;cursor:pointer;font-weight:600;font-size:13px;">Details</button>
                            <button style="padding:10px;background:#764ba2;color:white;border:none;border-radius:6px;cursor:pointer;font-weight:600;font-size:13px;">Book Now</button>
                        </div>
                    </div>
                </div>
                """
            html += "</div>"
            return html
        except Exception as e:
            return f"<div style='color:red;padding:20px;'>{str(e)}</div>"

    async def search_flights_ui(self, origin, dest, depart, return_date, passengers):
        try:
            results = await self.mcp.search_flights(origin, dest, depart, return_date if return_date else None, int(passengers))
            if not results.get("results"):
                return "<div style='padding:20px;text-align:center;color:#999;'>No flights found</div>"

            html = f"""
            <div style="display:grid;gap:12px;">
            """
            for flight in results["results"]:
                html += f"""
                <div style="border:1px solid #e0e0e0;border-radius:12px;padding:20px;background:#fff;display:grid;grid-template-columns:1fr 2fr 1fr;gap:20px;align-items:center;transition:all 0.3s;">
                    <div style="text-align:center;">
                        <div style="font-weight:600;font-size:16px;margin-bottom:4px;">{flight['airline']}</div>
                        <div style="color:#667eea;font-weight:bold;font-size:24px;">${flight['price']:.0f}</div>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr auto 1fr;gap:16px;align-items:center;">
                        <div style="text-align:center;">
                            <div style="font-size:18px;font-weight:bold;">{flight['departure_time']}</div>
                            <div style="font-size:12px;color:#666;margin-top:4px;">{origin}</div>
                        </div>
                        <div style="text-align:center;">
                            <div style="color:#999;font-size:13px;margin-bottom:4px;">{flight['duration']}</div>
                            <div style="width:60px;height:1px;background:#ddd;"></div>
                        </div>
                        <div style="text-align:center;">
                            <div style="font-size:18px;font-weight:bold;">{flight['arrival_time']}</div>
                            <div style="font-size:12px;color:#666;margin-top:4px;">{dest}</div>
                        </div>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
                        <button style="padding:10px;background:#667eea;color:white;border:none;border-radius:6px;cursor:pointer;font-weight:600;font-size:13px;">Details</button>
                        <button style="padding:10px;background:#764ba2;color:white;border:none;border-radius:6px;cursor:pointer;font-weight:600;font-size:13px;">Book</button>
                    </div>
                </div>
                """
            html += "</div>"
            return html
        except Exception as e:
            return f"<div style='color:red;padding:20px;'>{str(e)}</div>"


def build_ui(app: TransformTravelApp):
    """Build Transform to Travel App UI."""

    with gr.Blocks(
        title="Transform to Travel",
        theme=gr.themes.Soft(),
        css="""
        /* Global */
        :root {
            --primary: #667eea;
            --secondary: #764ba2;
            --accent: #ff9800;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f8f9fa;
        }

        /* Header */
        .header-container {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .header-container h1 {
            margin: 0;
            font-size: 36px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }

        .header-container p {
            margin: 8px 0 0 0;
            font-size: 16px;
            opacity: 0.95;
        }

        /* Tabs */
        .tabs {
            background: white;
            border-radius: 12px;
            margin: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }

        /* Chat */
        .chat-container {
            display: grid;
            grid-template-columns: 1fr 300px;
            gap: 20px;
            height: 600px;
        }

        .chatbot {
            border-radius: 12px;
            border: 1px solid #e0e0e0;
            background: white;
        }

        .events-panel {
            background: white;
            border-radius: 12px;
            border: 1px solid #e0e0e0;
            padding: 16px;
            overflow-y: auto;
            font-size: 12px;
        }

        /* Forms */
        .search-form {
            background: white;
            padding: 24px;
            border-radius: 12px;
            margin: 20px;
        }

        .search-form-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 16px;
            margin-bottom: 16px;
        }

        /* Buttons */
        button {
            transition: all 0.2s;
        }

        button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }

        /* Results */
        .results-container {
            padding: 20px;
        }

        @media (max-width: 768px) {
            .chat-container {
                grid-template-columns: 1fr;
            }
            .header-container h1 {
                font-size: 28px;
            }
        }
        """
    ) as demo:

        # Header
        gr.HTML("""
        <div class="header-container">
            <h1>✨ Transform to Travel</h1>
            <p>AI-Powered Travel Planning with Real-Time Bookings</p>
        </div>
        """)

        with gr.Tabs():
            # Chat Tab
            with gr.TabItem("💬 Chat & Plan", id="chat"):
                with gr.Row():
                    with gr.Column():
                        chatbot = gr.Chatbot(
                            label="Travel Assistant",
                            height=400,
                            show_copy_button=True
                        )

                        msg = gr.Textbox(
                            label="Tell me about your dream trip...",
                            placeholder="e.g., 'Plan a New Year's Eve trip to Paris for 2 people from NYC'",
                            lines=2
                        )

                        with gr.Row():
                            submit_btn = gr.Button("🚀 Send", size="lg")
                            clear_btn = gr.Button("🗑️ Clear")

                    with gr.Column(scale=0.3):
                        events = gr.HTML(
                            value="<p style='color:#999;font-size:12px;'>Live events appear here...</p>"
                        )

            # Hotels Tab
            with gr.TabItem("🏨 Hotels", id="hotels"):
                with gr.Group():
                    with gr.Row():
                        h_location = gr.Textbox("Location", value="Paris, France", scale=2)
                        h_guests = gr.Number("Guests", value=2, precision=0)

                    with gr.Row():
                        h_checkin = gr.Textbox("Check-in", value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
                        h_checkout = gr.Textbox("Check-out", value=(datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"))

                    h_search_btn = gr.Button("🔍 Search Hotels", size="lg", variant="primary")

                    h_results = gr.HTML(value="<p style='padding:20px;text-align:center;color:#999;'>Click search to find hotels</p>")

            # Flights Tab
            with gr.TabItem("✈️ Flights", id="flights"):
                with gr.Group():
                    with gr.Row():
                        f_origin = gr.Textbox("From", value="JFK", scale=1)
                        f_dest = gr.Textbox("To", value="CDG", scale=1)
                        f_passengers = gr.Number("Passengers", value=1, precision=0)

                    with gr.Row():
                        f_depart = gr.Textbox("Departure", value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
                        f_return = gr.Textbox("Return (optional)", value=(datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"))

                    f_search_btn = gr.Button("🔍 Search Flights", size="lg", variant="primary")

                    f_results = gr.HTML(value="<p style='padding:20px;text-align:center;color:#999;'>Click search to find flights</p>")

        # Event handlers
        async def chat_handler(message, history):
            if not message.strip():
                return history
            history = history + [[message, None]]
            response = await app.chat(message)
            history[-1][1] = response
            return history

        msg.submit(chat_handler, [msg, chatbot], [chatbot])
        submit_btn.click(chat_handler, [msg, chatbot], [chatbot])
        clear_btn.click(lambda: [], outputs=[chatbot])

        # Hotel search
        async def hotel_handler(loc, ci, co, g):
            return await app.search_hotels_ui(loc, ci, co, g)

        h_search_btn.click(hotel_handler, [h_location, h_checkin, h_checkout, h_guests], [h_results])

        # Flight search
        async def flight_handler(orig, d, dep, ret, p):
            return await app.search_flights_ui(orig, d, dep, ret, p)

        f_search_btn.click(flight_handler, [f_origin, f_dest, f_depart, f_return, f_passengers], [f_results])

        return demo


async def main():
    print("\n" + "=" * 60)
    print("🚀 Transform to Travel App (Figma Design)")
    print("=" * 60 + "\n")

    app = TransformTravelApp()
    print("🌱 Initializing...")
    await app.initialize()
    print("✅ Ready!")
    print("📖 Open http://localhost:7860\n")

    demo = build_ui(app)
    demo.queue().launch(server_name="0.0.0.0", server_port=7860)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
