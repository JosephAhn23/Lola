"""Pre-scripted demo flows for the AI Travel Concierge.

This module contains two complete demo journeys:
1. Cold Start (Mark) - No seeded preferences, agent learns through questions
2. Seeded (Shreya) - Pre-loaded preferences, agent personalizes instantly

Each journey is a sequence of user messages with expected pauses and outcomes.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class DemoStep:
    """Represents one step in the demo flow."""
    user_message: str
    pause_before: float = 2.0  # Seconds to pause before sending this message
    pause_after: float = 3.0   # Seconds to pause after agent responds
    description: str = ""       # Internal note about what this step demonstrates
    is_voice_input: bool = False  # Whether this should be spoken aloud


class DemoFlow:
    """Base class for demo flows."""

    def __init__(self, user_id: str, title: str):
        self.user_id = user_id
        self.title = title
        self.steps: List[DemoStep] = []

    def get_steps(self) -> List[DemoStep]:
        """Return all steps in this flow."""
        return self.steps

    def get_total_steps(self) -> int:
        """Return total number of steps."""
        return len(self.steps)


class ColdStartDemo(DemoFlow):
    """Cold Start Journey (Mark) - No prior preferences.

    Demonstrates:
    - Agent asking clarifying questions
    - Building context through conversation
    - Real-time search integration (Tavily)
    - Calendar export

    Duration: ~6-8 minutes
    """

    def __init__(self):
        super().__init__("Mark", "Cold Start Journey - Learning Your Preferences")
        self._build_flow()

    def _build_flow(self):
        """Build the cold start flow."""
        self.steps = [
            DemoStep(
                user_message="I'm interested in winter travel. I like places where you can see snow.",
                pause_before=2.0,
                pause_after=4.0,
                description="User introduces winter travel preference",
                is_voice_input=True
            ),
            DemoStep(
                user_message="I really love Nordic countries. What about visiting Norway in December?",
                pause_before=3.0,
                pause_after=4.0,
                description="User narrows down to Norway + December",
                is_voice_input=True
            ),
            DemoStep(
                user_message="I'd like a 5-day itinerary for Oslo and Lillehammer in mid-December. I prefer mid-range accommodations and want to do some skiing.",
                pause_before=3.0,
                pause_after=5.0,
                description="User provides specific requirements; agent searches flights/hotels",
                is_voice_input=True
            ),
            DemoStep(
                user_message="Yes, give me the calendar please.",
                pause_before=2.0,
                pause_after=4.0,
                description="User requests calendar export; agent generates .ics file",
                is_voice_input=True
            ),
        ]


class SeededDemo(DemoFlow):
    """Seeded Journey (Shreya) - Preferences already known.

    Demonstrates:
    - Mem0 long-term memory recall
    - Instant personalization (no need to repeat preferences)
    - Auto-personalized search results
    - Chain-of-thought reasoning

    Duration: ~5-7 minutes
    """

    def __init__(self):
        super().__init__("Shreya", "Seeded Journey - Memory-Driven Personalization")
        self._build_flow()

    def _build_flow(self):
        """Build the seeded flow."""
        self.steps = [
            DemoStep(
                user_message="I'm planning to visit Lisbon next month. Can you find me some good options?",
                pause_before=2.0,
                pause_after=4.0,
                description="User asks for Lisbon trip; agent recalls Shreya's preferences",
                is_voice_input=True
            ),
            DemoStep(
                user_message="What about flights? I'm leaving from Atlanta on March 15th and returning March 22nd.",
                pause_before=3.0,
                pause_after=4.0,
                description="User provides dates; agent searches with airline preference (Delta)",
                is_voice_input=True
            ),
            DemoStep(
                user_message="Any vegetarian restaurants near Príncipe Real neighborhood?",
                pause_before=3.0,
                pause_after=4.0,
                description="Agent remembers Shreya is vegetarian and searches accordingly",
                is_voice_input=True
            ),
            DemoStep(
                user_message="Generate my Lisbon itinerary calendar.",
                pause_before=2.0,
                pause_after=4.0,
                description="User requests calendar; agent exports complete itinerary",
                is_voice_input=True
            ),
        ]


# Demo registry for easy access
DEMO_FLOWS = {
    "cold_start": ColdStartDemo(),
    "seeded": SeededDemo(),
}


def get_demo_flow(flow_name: str) -> Optional[DemoFlow]:
    """Get a demo flow by name.

    Args:
        flow_name: 'cold_start' or 'seeded'

    Returns:
        DemoFlow instance or None if not found
    """
    return DEMO_FLOWS.get(flow_name)


def get_all_flows() -> dict:
    """Get all available demo flows."""
    return DEMO_FLOWS


def format_step_info(flow: DemoFlow, step_index: int) -> str:
    """Format step information for display.

    Returns a string like: "Step 3 of 12 - Building context through conversation"
    """
    total = flow.get_total_steps()
    step = flow.steps[step_index] if step_index < len(flow.steps) else None

    if step:
        return f"Step {step_index + 1} of {total} - {step.description}"
    else:
        return f"Step {step_index + 1} of {total}"


def get_reasoning_for_step(step_index: int, user_message: str, flow_name: str) -> str:
    """Generate chain-of-thought reasoning for a given step.

    This provides transparency into the agent's thinking process.
    """
    reasoning_templates = {
        0: {
            "cold_start": """
            💭 **Agent Reasoning:**
            1. User mentioned "winter travel" and "snow"
            2. Extract preference: Winter destinations, scenic snow areas
            3. Decision: Ask clarifying questions about destination type and budget
            4. Action: Respond with suggestions (Alps, Nordic countries, ski resorts)
            """,
            "seeded": """
            💭 **Agent Reasoning:**
            1. User asked about Lisbon visit
            2. Retrieve from memory: Shreya = adventure-lover, outdoor enthusiast
            3. Extract from Mem0: "Shreya likes boutique hotels and walkable neighborhoods"
            4. Search strategy: Focus on walkable districts, outdoor activities
            5. Action: Recommend neighborhoods matching her outdoor interests
            """
        },
        1: {
            "cold_start": """
            💭 **Agent Reasoning:**
            1. User narrowed down to Nordic countries + Norway + December
            2. Update context: Winter destination confirmed = Norway in December
            3. Search focus: Norwegian destinations, December weather, activities
            4. Decision: Confirm interest and ask for specifics (cities, budget, accommodation)
            5. Action: Search for Norway travel options
            """,
            "seeded": """
            💭 **Agent Reasoning:**
            1. User provided travel dates (March 15-22)
            2. Retrieve from Mem0: "Shreya flies Delta due to SkyMiles membership"
            3. Retrieve from Mem0: "Shreya lives in Atlanta"
            4. Search strategy: Atlanta (ATL) → Lisbon, prioritize Delta flights
            5. Tool call: search_logistics() with date range and airline preference
            """
        },
        2: {
            "cold_start": """
            💭 **Agent Reasoning:**
            1. User specified: Oslo + Lillehammer + skiing + mid-range hotels
            2. Update context: Full itinerary requirements captured
            3. Search strategy: Implement three-part search
               - Flights: Luxury (Oslo/Lillehammer flights)
               - Hotels: Mid-range (€100-150/night)
               - Activities: Skiing + sightseeing
            4. Tool calls:
               - search_logistics() for flights and hotels
               - search_general() for skiing and sightseeing options
            """,
            "seeded": """
            💭 **Agent Reasoning:**
            1. User asked for vegetarian restaurants in Príncipe Real
            2. Retrieve from Mem0: "Shreya is vegetarian"
            3. This confirms system has correct preferences
            4. Search strategy: search_general() for "vegetarian restaurants Príncipe Real Lisbon"
            5. Tool call: search_general() with vegetarian + neighborhood filter
            """
        },
        3: {
            "cold_start": """
            💭 **Agent Reasoning:**
            1. User requested calendar export
            2. Gather all itinerary details: flights, hotels, activities, dates
            3. Structure: 5-day itinerary (Dec 13-17)
            4. Tool call: generate_calendar_ics() with all event details
            5. Output: Create .ics file with flights, hotel stays, activities
            """,
            "seeded": """
            💭 **Agent Reasoning:**
            1. User requested Lisbon itinerary calendar
            2. Compile: flights (Mar 15-22), hotels (Príncipe Real area), restaurants, activities
            3. Structure: 7-day itinerary
            4. Tool call: generate_calendar_ics() with Shreya's personalized events
            5. Output: Create .ics file; show in calendar (Shreya can import)
            """
        }
    }

    reasoning = reasoning_templates.get(step_index, {}).get(flow_name, "")
    if reasoning:
        return reasoning.strip()

    return f"""
    💭 **Agent Reasoning:**
    Processing user message: "{user_message}"
    - Analyzing context and preferences
    - Determining next action
    - Preparing response
    """
