"""Automated Gradio UI for guided demo of the AI Travel Concierge.

This module adds:
- "Start Guided Demo" button that runs a pre-scripted conversation
- "Replay Last Demo" button to replay the same conversation
- Auto-reasoning logs (chain-of-thought) before each response
- Demo status display (Step X of Y)
- Voice playback support for demo messages
"""
import warnings
warnings.filterwarnings("ignore")

import asyncio
import gradio as gr
import os
import sys
import json
import traceback
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from datetime import datetime
import time

from agent import TravelAgent
from config import get_config, validate_dependencies
from voice import speak_text
from demo_script import get_demo_flow, format_step_info, get_reasoning_for_step, DemoFlow


def load_css() -> str:
    """Load CSS from external file."""
    css_path = Path(__file__).parent / "assets" / "styles.css"
    try:
        return css_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


class AutomatedDemoUI:
    """Gradio UI with automated demo capabilities."""

    def __init__(self, config=None):
        self.config = config or get_config()
        self.agent = TravelAgent(config=self.config)
        self.current_user_id = "Mark"  # Default to cold start user
        self.demo_history: List[dict] = []  # Store demo conversation
        self.demo_running = False
        self.current_flow: Optional[DemoFlow] = None
        self.current_step = 0

    async def initialize(self):
        """Initialize the UI."""
        try:
            await self.agent.initialize_seed_data()
            print("✅ Demo UI initialized")
        except Exception as e:
            print(f"⚠️  Warning: {e}")

    async def start_guided_demo(self, demo_type: str) -> Tuple[List[dict], str, str]:
        """Start the guided demo flow.

        Args:
            demo_type: 'cold_start' or 'seeded'

        Returns:
            Tuple of (chat_history, status_message, demo_info)
        """
        if self.demo_running:
            return [], "❌ Demo already running. Stop current demo first.", ""

        self.demo_running = True
        self.current_flow = get_demo_flow(demo_type)

        if not self.current_flow:
            return [], f"❌ Unknown demo type: {demo_type}", ""

        self.current_user_id = self.current_flow.user_id
        self.current_step = 0
        self.demo_history = []

        # Get user context
        await self.agent._get_or_create_user_ctx(self.current_user_id)

        demo_info = f"""
        🎬 **Demo Started: {self.current_flow.title}**
        User: {self.current_user_id}
        Total steps: {self.current_flow.get_total_steps()}

        The demo will run automatically. Sit back and watch!
        """

        return self.demo_history, f"▶️ Demo starting for {self.current_user_id}...", demo_info

    async def run_demo_step(self) -> Tuple[List[dict], str, str, Optional[str]]:
        """Run one step of the guided demo.

        Returns:
            Tuple of (chat_history, status, thinking, voice_file)
        """
        if not self.demo_running or not self.current_flow:
            return self.demo_history, "❌ No demo running", "", None

        if self.current_step >= len(self.current_flow.steps):
            self.demo_running = False
            return (
                self.demo_history,
                f"✅ Demo complete! ({self.current_flow.get_total_steps()} steps)",
                "🎉 **Demo Finished!** Click 'Replay Demo' to run it again.",
                None
            )

        step = self.current_flow.steps[self.current_step]
        user_message = step.user_message

        # Add user message to history
        self.demo_history.append({"role": "user", "content": user_message})

        # Show status
        status = format_step_info(self.current_flow, self.current_step)

        # Get reasoning for this step
        reasoning = get_reasoning_for_step(
            self.current_step,
            user_message,
            "cold_start" if self.current_flow.user_id == "Mark" else "seeded"
        )

        # Stream the agent response
        final_response = ""
        try:
            async for partial_response, evt in self.agent.stream_chat_turn_with_events(
                self.current_user_id,
                user_message
            ):
                final_response = partial_response

            # Add assistant message to history
            self.demo_history.append({"role": "assistant", "content": final_response})

            # Generate voice output for demo
            voice_file = None
            try:
                # Speak a shortened version of the response
                short_response = final_response.replace("**", "").replace("*", "")[:150]
                voice_file = speak_text(short_response)
            except Exception as e:
                print(f"⚠️  Voice generation skipped: {e}")

        except Exception as e:
            error_msg = f"Error during step {self.current_step}: {str(e)}"
            self.demo_history.append({"role": "assistant", "content": error_msg})
            self.demo_running = False
            return self.demo_history, f"❌ {error_msg}", reasoning, None

        # Increment step counter
        self.current_step += 1

        return self.demo_history, status, reasoning, voice_file

    async def replay_demo(self) -> Tuple[List[dict], str, str]:
        """Replay the last demo from saved history.

        Returns:
            Tuple of (chat_history, status, message)
        """
        if not self.demo_history:
            return [], "❌ No demo history to replay", "No previous demo found."

        if not self.current_flow:
            return self.demo_history, "❌ No flow loaded", ""

        # Reset demo state
        self.current_step = 0
        self.demo_running = True

        replay_message = f"""
        🔄 **Replaying Demo: {self.current_flow.title}**

        Running {len(self.current_flow.steps)} steps automatically...
        """

        return self.demo_history, "▶️ Replaying demo...", replay_message

    async def stop_demo(self) -> str:
        """Stop the running demo."""
        self.demo_running = False
        self.demo_history = []
        self.current_step = 0
        self.current_flow = None
        return "⏹️ Demo stopped."

    def create_interface(self) -> gr.Blocks:
        """Create the automated demo Gradio interface."""

        css = load_css()

        redis_theme = gr.themes.Soft(
            primary_hue=gr.themes.colors.yellow,
            secondary_hue=gr.themes.colors.slate,
        ).set(
            background_fill_primary="#091A23",
            background_fill_secondary="#163341",
            button_primary_background_fill="#DCFF1E",
            button_primary_text_color="#091A23",
            button_secondary_background_fill="#5C707A",
            button_secondary_text_color="#FFFFFF",
            input_background_fill="#091A23",
            body_text_color="#FFFFFF",
        )

        with gr.Blocks(
            title="AI Travel Concierge - Automated Demo",
            theme=redis_theme,
            css=css
        ) as interface:

            gr.HTML("""
                <div style="text-align: center; margin: 16px 0;">
                    <h1 style="color: #FFFFFF; margin-bottom: 10px;">🎬 AI Travel Concierge - Automated Demo</h1>
                    <p style="color: #DCFF1E; font-size: 16px;">
                        Self-guided, error-proof demo for interviews
                    </p>
                    <p style="color: #8A99A0; font-size: 12px;">
                        Watch the agent run through a pre-scripted conversation
                    </p>
                </div>
            """)

            # Demo control section
            with gr.Row():
                with gr.Column(scale=1):
                    gr.HTML("<p style='color: #DCFF1E; font-weight: bold;'>🎬 Demo Control</p>")

                    demo_choice = gr.Radio(
                        choices=[
                            ("Cold Start (Mark - No preferences)", "cold_start"),
                            ("Seeded (Shreya - With preferences)", "seeded")
                        ],
                        value="cold_start",
                        label="Choose Demo Flow",
                        interactive=True
                    )

                    with gr.Row():
                        start_btn = gr.Button("▶️ Start Demo", scale=1)
                        stop_btn = gr.Button("⏹️ Stop Demo", scale=1)

                    with gr.Row():
                        next_step_btn = gr.Button("▶️ Next Step", scale=1)
                        replay_btn = gr.Button("🔄 Replay Demo", scale=1)

                    demo_info = gr.Textbox(
                        label="Demo Info",
                        interactive=False,
                        lines=4,
                        value="Select a demo and click 'Start Demo' to begin."
                    )

            # Main content
            with gr.Row(equal_height=True):
                # Left: Chat display
                with gr.Column(scale=2):
                    chatbot = gr.Chatbot(
                        value=[],
                        label="💬 Demo Conversation",
                        height=600,
                        show_copy_button=True
                    )

                # Right: Reasoning + Status
                with gr.Column(scale=1):
                    # Demo status
                    status_display = gr.Textbox(
                        label="📍 Status",
                        value="Ready to start",
                        interactive=False,
                        lines=2
                    )

                    # Thinking panel
                    thinking_panel = gr.Markdown(
                        value="## 💭 Thinking\n\n(Agent reasoning will appear here)",
                        label="Agent Reasoning"
                    )

                    # Voice output
                    gr.HTML("<p style='color: #DCFF1E; font-weight: bold;'>🔊 Audio</p>")
                    voice_output = gr.Audio(
                        label="Agent speech",
                        interactive=False
                    )

            # State management
            chat_state = gr.State(value=[])

            # ============================================================================
            # EVENT HANDLERS
            # ============================================================================

            async def handle_start_demo(demo_type: str) -> Tuple[List, str, str]:
                """Start the guided demo."""
                history, status, info = await self.start_guided_demo(demo_type)
                return history, status, info

            async def handle_next_step() -> Tuple[List, str, str, Optional[str]]:
                """Run the next step of the demo."""
                history, status, reasoning, voice = await self.run_demo_step()
                return history, status, reasoning, voice

            async def handle_replay() -> Tuple[List, str, str]:
                """Replay the demo."""
                history, status, info = await self.replay_demo()
                return history, status, info

            async def handle_stop() -> str:
                """Stop the demo."""
                return await self.stop_demo()

            # Bind events
            start_btn.click(
                handle_start_demo,
                inputs=[demo_choice],
                outputs=[chatbot, status_display, demo_info],
                queue=True
            )

            next_step_btn.click(
                handle_next_step,
                outputs=[chatbot, status_display, thinking_panel, voice_output],
                queue=True
            )

            replay_btn.click(
                handle_replay,
                outputs=[chatbot, status_display, demo_info],
                queue=True
            )

            stop_btn.click(
                handle_stop,
                outputs=[status_display],
                queue=True
            )

        return interface


async def main():
    """Main entry point."""
    print("🚀 Initializing Automated Demo UI...")

    if not validate_dependencies():
        print("❌ Dependency validation failed.")
        sys.exit(1)

    # Create UI
    ui = AutomatedDemoUI()
    await ui.initialize()
    interface = ui.create_interface()

    print("🎬 Launching automated demo UI at http://localhost:7860")
    interface.queue(max_size=10).launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )


if __name__ == "__main__":
    asyncio.run(main())
