"""Voice-Enhanced Gradio UI for the AI Travel Concierge.

This module extends the original Gradio UI with:
- Speech-to-text input via OpenAI Whisper (local)
- Text-to-speech output via pyttsx3 (offline)
- Chain-of-thought reasoning toggle
- Enhanced persona-driven responses
"""
import warnings
warnings.filterwarnings("ignore")
import asyncio
import gradio as gr
import os
import subprocess
import platform
import json
import traceback
import sys
from typing import List, Dict, Optional, Tuple
from pathlib import Path

from agent import TravelAgent
from config import get_config, validate_dependencies
from voice import transcribe_audio, speak_text

# ============================================================================
# HELPER FUNCTIONS (same as original gradio_app.py)
# ============================================================================

def _global_excepthook(exc_type, exc_value, exc_traceback):
    try:
        if issubclass(exc_type, KeyboardInterrupt):
            return sys.__excepthook__(exc_type, exc_value, exc_traceback)
        print("🚨 Unhandled exception in gradio_app_voice.py", flush=True)
        traceback.print_exception(exc_type, exc_value, exc_traceback)
    except Exception:
        pass


def _asyncio_exception_handler(loop, context):
    try:
        msg = context.get("message")
        exc = context.get("exception")
        if msg:
            print(f"🚨 Unhandled asyncio exception: {msg}", flush=True)
        else:
            print("🚨 Unhandled asyncio exception", flush=True)
        if exc:
            traceback.print_exception(type(exc), exc, getattr(exc, "__traceback__", None))
    except Exception:
        pass


try:
    sys.excepthook = _global_excepthook  # type: ignore[assignment]
    try:
        loop = asyncio.get_event_loop()
        loop.set_exception_handler(_asyncio_exception_handler)
    except Exception:
        pass
except Exception:
    pass


def load_css() -> str:
    """Load CSS from external file."""
    css_path = Path(__file__).parent / "assets" / "styles.css"
    try:
        return css_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Warning: CSS file not found at {css_path}")
        return ""


def open_calendar_file(file_path: str) -> tuple[str, bool]:
    """Open a calendar file with the system's default calendar application."""
    if not file_path or not os.path.exists(file_path):
        return "❌ Calendar file not found", False

    try:
        system = platform.system()
        if system == "Darwin":
            subprocess.run(["open", file_path], check=True)
            return "📅 Calendar opened with Calendar.app", True
        elif system == "Windows":
            subprocess.run(["start", file_path], shell=True, check=True)
            return "📅 Calendar opened with default calendar app", True
        elif system == "Linux":
            subprocess.run(["xdg-open", file_path], check=True)
            return "📅 Calendar opened with default calendar app", True
        else:
            return f"❓ Unsupported system: {system}", False
    except subprocess.CalledProcessError as e:
        return f"❌ Failed to open calendar: {e}", False
    except FileNotFoundError:
        if system == "Linux":
            return "❌ xdg-open not found. Please install xdg-utils", False
        else:
            return "❌ System command not found", False
    except Exception as e:
        return f"❌ Error opening calendar: {e}", False


def open_calendar_folder(folder_path: str) -> tuple[str, bool]:
    """Open the calendars folder with the system's default file explorer."""
    try:
        if not folder_path or not os.path.isdir(folder_path):
            return "⚠️ No calendar folder found yet. Generate a calendar to create it.", False
        system = platform.system()
        if system == "Darwin":
            subprocess.run(["open", folder_path], check=True)
            return "📂 Opened calendars folder in Finder", True
        elif system == "Windows":
            subprocess.run(["explorer", folder_path], check=True)
            return "📂 Opened calendars folder in Explorer", True
        elif system == "Linux":
            subprocess.run(["xdg-open", folder_path], check=True)
            return "📂 Opened calendars folder", True
        else:
            return f"❓ Unsupported system: {system}", False
    except subprocess.CalledProcessError as e:
        return f"❌ Failed to open folder: {e}", False
    except FileNotFoundError:
        return "❌ System command not found", False
    except Exception as e:
        return f"❌ Error opening folder: {e}", False


class VoiceEnhancedTravelAgentUI:
    """Gradio UI wrapper for the TravelAgent with voice I/O and chain-of-thought."""

    def __init__(self, config=None):
        """Initialize the UI with a travel agent instance."""
        self.config = config or get_config()
        self.agent = TravelAgent(config=self.config)
        self.current_user_id = self._get_default_user_id_from_seed()
        self.history_steps = 20
        self.initial_history = []
        self.user_ids = []
        self.latest_calendar_file = None
        self.show_reasoning = False  # Chain-of-thought toggle state

    def _get_default_user_id_from_seed(self) -> str:
        """Derive default user ID from first user in context/seed.json."""
        try:
            seed_path = Path(__file__).parent / "context" / "seed.json"
            data = json.loads(seed_path.read_text(encoding="utf-8"))
            user_memories = data.get("user_memories", {})
            if isinstance(user_memories, dict) and user_memories:
                return next(iter(user_memories.keys()))
        except Exception as e:
            print(f"⚠️ Warning: Could not determine default user from seed: {e}")
            return "Tyler"

    async def initialize_chat_history(self):
        """Initialize seed data and load initial chat history."""
        try:
            await self.agent.initialize_seed_data()
            users = self.agent.get_all_user_ids()
            sorted_users = sorted(users)
            if self.current_user_id in sorted_users:
                sorted_users.remove(self.current_user_id)
                self.user_ids = [self.current_user_id] + sorted_users
            else:
                self.user_ids = sorted_users
            self.initial_history = await self.agent.get_chat_history(
                self.current_user_id, n=self.history_steps * 2
            )
            print(f"✅ Loaded {len(self.initial_history)} initial messages for user: {self.current_user_id}")
        except Exception as e:
            print(f"⚠️ Warning: Could not load initial chat history: {e}")
            self.initial_history = []

    async def switch_user(self, new_user_id: str) -> List[dict]:
        """Switch to a different user profile and load their chat history."""
        if new_user_id == self.current_user_id:
            return await self.agent.get_chat_history(self.current_user_id, n=self.history_steps * 2)

        self.current_user_id = new_user_id
        self.agent._get_or_create_user_ctx(new_user_id)
        return await self.agent.get_chat_history(new_user_id, n=self.history_steps * 2)

    async def clear_chat_history(self) -> List[dict]:
        """Clear chat history for the current user."""
        if not self.current_user_id:
            return []
        try:
            ctx = self.agent._get_or_create_user_ctx(self.current_user_id)
            await ctx.agent.model_context.clear()
            print(f"✅ Cleared chat history for user: {self.current_user_id}")
            return []
        except Exception as e:
            print(f"❌ Error clearing chat history: {e}")
            return []

    async def handle_voice_input(self, audio_file: Optional[str]) -> Tuple[str, str]:
        """Handle voice input and transcribe to text.

        Args:
            audio_file: Path to audio file from Gradio Audio component

        Returns:
            Tuple of (transcribed_text, status_message)
        """
        if not audio_file:
            return "", "❌ No audio provided"

        try:
            print(f"🎤 Processing voice input: {audio_file}")
            transcribed_text = transcribe_audio(audio_file)

            if transcribed_text.startswith("[") and transcribed_text.endswith("]"):
                return "", f"❌ Transcription failed: {transcribed_text}"

            return transcribed_text, f"✅ Transcribed: {transcribed_text[:50]}..."
        except Exception as e:
            print(f"❌ Voice input error: {e}")
            return "", f"❌ Error: {str(e)}"

    async def handle_streaming_chat_with_voice(
        self,
        message: str,
        history: List[dict],
        events: List[dict],
        calendar_file: Optional[str],
        show_reasoning: bool = False
    ):
        """Handle streaming chat with optional voice output and reasoning."""
        if not message.strip():
            events_html = ""
            yield history, events, events_html, calendar_file, None, gr.update(visible=True), gr.update(value="", visible=False)
            return

        # Add user message
        history = history + [{"role": "user", "content": message}]
        events = []
        yield history, events, "", calendar_file, None, gr.update(visible=True), gr.update(value="", visible=False)

        # Initialize assistant message
        history = history + [{"role": "assistant", "content": '<span class="thinking-animation">●●●</span>'}]
        events_html = "".join([e.get("html", "") for e in events[-200:]])
        yield history, events, events_html, calendar_file, None, gr.update(visible=True), gr.update(value="", visible=False)

        final_response = ""
        calendar_generated = False
        latest_calendar_file = calendar_file

        try:
            async for partial_response, evt in self.agent.stream_chat_turn_with_events(
                self.current_user_id,
                message,
                show_reasoning=show_reasoning
            ):
                history[-1] = {"role": "assistant", "content": partial_response}
                final_response = partial_response

                if evt and evt.get("type") == "tool_result" and evt.get("tool_name") == "generate_calendar_ics":
                    calendar_generated = True
                    if evt.get("file_path"):
                        latest_calendar_file = evt.get("file_path")
                        self.latest_calendar_file = latest_calendar_file

                if evt is not None:
                    events = events + [evt]

                events_html = "".join([e.get("html", "") for e in events[-200:]])
                yield history, events, events_html, latest_calendar_file, None, gr.update(visible=True), gr.update(value="", visible=False)

            # Generate voice output for final response
            voice_file = None
            try:
                # Extract plain text from response (remove markdown formatting)
                plain_text = final_response.replace("**", "").replace("*", "")[:200]  # First 200 chars
                voice_file = speak_text(plain_text)
                print(f"🔊 Generated voice output: {voice_file}")
            except Exception as e:
                print(f"⚠️  Voice output skipped: {e}")

            yield history, events, events_html, latest_calendar_file, voice_file, gr.update(visible=True), gr.update(value="", visible=False)

        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            history[-1] = {"role": "assistant", "content": error_msg}
            print(f"❌ Error during streaming chat: {e}", flush=True)
            events_html = "".join([e.get("html", "") for e in events[-200:]])
            yield history, events, events_html, latest_calendar_file, None, gr.update(visible=True), gr.update(value="", visible=False)

    def create_interface(self) -> gr.Blocks:
        """Create and return the voice-enhanced Gradio interface."""

        css = load_css()

        redis_theme = gr.themes.Soft(
            font=[
                gr.themes.GoogleFont("Space Grotesk"),
                "ui-sans-serif",
                "system-ui",
                "sans-serif"
            ],
            font_mono=[
                gr.themes.GoogleFont("Space Mono"),
                "ui-monospace",
                "Consolas",
                "monospace"
            ],
            primary_hue=gr.themes.colors.yellow,
            secondary_hue=gr.themes.colors.slate,
            neutral_hue=gr.themes.colors.slate
        ).set(
            background_fill_primary="#091A23",
            background_fill_secondary="#163341",
            background_fill_primary_dark="#091A23",
            background_fill_secondary_dark="#163341",
            button_primary_background_fill="#DCFF1E",
            button_primary_background_fill_dark="#DCFF1E",
            button_primary_text_color="#091A23",
            button_primary_text_color_dark="#091A23",
            button_secondary_background_fill="#5C707A",
            button_secondary_background_fill_hover="#2D4754",
            button_secondary_border_color="#5C707A",
            button_secondary_border_color_hover="#2D4754",
            button_secondary_text_color="#FFFFFF",
            button_secondary_text_color_hover="#FFFFFF",
            input_background_fill="#091A23",
            body_text_color="#FFFFFF",
            checkbox_label_background_fill="#091A23",
            checkbox_label_text_color="#FFFFFF",
            checkbox_label_text_color_selected="#FFFFFF",
            color_accent_soft="#163341",
            border_color_accent_subdued="#FFFFFF",
            panel_border_color_dark="#8A99A0",
            panel_border_width_dark="1px",
            panel_background_fill_dark="#091A23",
            stat_background_fill="#C795E3",
            stat_background_fill_dark="#C795E3"
        )

        with gr.Blocks(
            title="AI Travel Concierge (Voice-Enabled)",
            theme=redis_theme,
            css=css
        ) as interface:

            gr.HTML("""
                <div style="text-align: center; margin: 8px 0; font-family: 'Space Grotesk', sans-serif;">
                    <h1 style="color: #FFFFFF; margin-bottom: 10px; font-weight: 500;">🎤 AI Travel Concierge (Voice-Enabled)</h1>
                    <p style="color: #DCFF1E; font-size: 18px; font-weight: 500;">
                        Speak your travel dreams. Listen to expert recommendations.
                    </p>
                    <p style="color: #8A99A0; font-size: 14px;">
                        Powered by Whisper, pyttsx3, Redis, Mem0, and OpenAI
                    </p>
                </div>
            """)

            # User tabs
            with gr.Row(elem_classes=["user-selector-container"], equal_height=True):
                user_tab_components = {}
                with gr.Tabs(selected=0) as user_tabs:
                    for uid in (self.user_ids or [self.current_user_id]):
                        with gr.TabItem(label=uid) as tab:
                            user_tab_components[uid] = tab

            # Main content
            with gr.Row(equal_height=True):
                # Left: Chat + Voice
                with gr.Column(scale=2):
                    # Chat display
                    chatbot = gr.Chatbot(
                        value=self.initial_history,
                        label="💬 Travel Agent Chat",
                        height=600,
                        show_copy_button=True,
                        elem_classes="chatbot-container"
                    )

                    # Voice input section
                    gr.HTML("<hr style='border: 1px solid #5C707A; margin: 20px 0;'>")
                    gr.HTML("<p style='color: #DCFF1E; font-weight: bold;'>🎤 Voice Input</p>")

                    voice_input = gr.Audio(
                        sources=["microphone"],
                        type="filepath",
                        label="Click to record your question",
                        elem_classes="voice-input"
                    )

                    voice_status = gr.Textbox(
                        label="Transcription Status",
                        interactive=False,
                        lines=1
                    )

                    # Chat input (text)
                    msg = gr.Textbox(
                        label="Or type your question:",
                        placeholder="Where should I travel? What flights are available?",
                        lines=3,
                        elem_classes="message-input"
                    )

                    # Control buttons
                    with gr.Row():
                        send_btn = gr.Button("📤 Send", scale=1)
                        clear_btn = gr.Button("🗑️ Clear Chat", scale=1)

                    # Chain-of-thought toggle
                    show_reasoning_toggle = gr.Checkbox(
                        label="💭 Show Agent Reasoning (Chain-of-thought)",
                        value=False,
                        info="Enable to see the agent's thinking process before recommendations"
                    )

                    # Voice output
                    gr.HTML("<hr style='border: 1px solid #5C707A; margin: 20px 0;'>")
                    gr.HTML("<p style='color: #DCFF1E; font-weight: bold;'>🔊 Voice Output</p>")

                    voice_output = gr.Audio(
                        label="Agent's spoken response",
                        interactive=False,
                        type="filepath"
                    )

                # Right: Events panel
                with gr.Column(scale=1):
                    gr.HTML("<p style='color: #DCFF1E; font-weight: bold;'>🤖 Agent Events</p>")
                    events_panel = gr.HTML(value="""
                        <div style="height: 600px; padding: 15px; background: #163341; border-radius: 8px; color: #8A99A0; overflow-y: auto;">
                            <div style="text-align: center; margin-top: 250px;">
                                <p>Agent events will appear here</p>
                            </div>
                        </div>
                    """)

                    # Calendar controls
                    calendar_open_btn = gr.Button(
                        "📅 Open Calendar",
                        scale=1,
                        visible=True,
                        elem_classes="calendar-button"
                    )
                    calendar_status = gr.Textbox(
                        label="Calendar Status",
                        value="",
                        interactive=False,
                        visible=False
                    )

            # State management
            events_state = gr.State(value=[])
            calendar_file_state = gr.State(value=None)

            # ============================================================================
            # EVENT HANDLERS
            # ============================================================================

            # Voice input handler
            async def handle_voice_submission():
                """Handle voice input: transcribe and submit."""
                try:
                    transcribed, status = await self.handle_voice_input(voice_input.value)
                    if transcribed:
                        # Automatically submit the transcribed text
                        return transcribed, status, transcribed
                    else:
                        return "", status, ""
                except Exception as e:
                    return "", f"❌ Error: {e}", ""

            # Chat submission handler
            async def handle_submit_and_clear(
                message: str,
                history: List[dict],
                events: List[dict],
                calendar_file: Optional[str],
                show_reasoning: bool
            ):
                """Handle message submission with voice output."""
                async for h, ev, html, cal_file, voice_file, btn_update, status_update in self.handle_streaming_chat_with_voice(
                    message, history, events, calendar_file, show_reasoning
                ):
                    yield h, ev, html, "", cal_file, btn_update, status_update, voice_file

            # Voice input -> auto-submit
            voice_input.change(
                handle_voice_submission,
                outputs=[msg, voice_status, msg],
                queue=True
            )

            # Text submission
            msg.submit(
                handle_submit_and_clear,
                [msg, chatbot, events_state, calendar_file_state, show_reasoning_toggle],
                [chatbot, events_state, events_panel, msg, calendar_file_state, calendar_open_btn, calendar_status, voice_output],
                queue=True
            )

            send_btn.click(
                handle_submit_and_clear,
                [msg, chatbot, events_state, calendar_file_state, show_reasoning_toggle],
                [chatbot, events_state, events_panel, msg, calendar_file_state, calendar_open_btn, calendar_status, voice_output],
                queue=True
            )

            # User switcher
            def make_handle_tab(user_id: str):
                async def _handler():
                    try:
                        history = await self.switch_user(user_id)
                        initial_events_html = """
                        <div style="height: 600px; padding: 15px; background: #163341; border-radius: 8px; color: #8A99A0; overflow-y: auto;">
                            <div style="text-align: center; margin-top: 250px;">
                                <p>🤖 Agent events will appear here</p>
                            </div>
                        </div>
                        """
                        return history, [], initial_events_html, "", None, gr.update(visible=True), gr.update(value="", visible=False)
                    except Exception as e:
                        print(f"Error switching user: {e}")
                        return [], [], "", "", None, gr.update(visible=True), gr.update(value="", visible=False)
                return _handler

            for uid, tab in (user_tab_components or {}).items():
                tab.select(
                    make_handle_tab(uid),
                    outputs=[chatbot, events_state, events_panel, msg, calendar_file_state, calendar_open_btn, calendar_status],
                    queue=True
                )

            # Clear chat
            async def handle_clear_chat():
                cleared_history = await self.clear_chat_history()
                initial_events_html = """
                <div style="height: 600px; padding: 15px; background: #163341; border-radius: 8px; color: #8A99A0; overflow-y: auto;">
                    <div style="text-align: center; margin-top: 250px;">
                        <p>🤖 Agent events will appear here</p>
                    </div>
                </div>
                """
                return cleared_history, [], initial_events_html, "", None, gr.update(visible=True), gr.update(value="", visible=False)

            clear_btn.click(
                handle_clear_chat,
                outputs=[chatbot, events_state, events_panel, msg, calendar_file_state, calendar_open_btn, calendar_status],
                queue=True
            )

            # Calendar open
            def handle_calendar_open():
                folder_path = str((Path(__file__).parent / "assets" / "calendars" / self.current_user_id).absolute())
                message, success = open_calendar_folder(folder_path)
                return gr.update(value=message, visible=True)

            calendar_open_btn.click(
                handle_calendar_open,
                outputs=[calendar_status],
                queue=True
            )

        return interface


async def main():
    """Main entry point."""
    print("🚀 Initializing Voice-Enhanced AI Travel Concierge...")

    # Validate dependencies
    if not validate_dependencies():
        print("❌ Dependency validation failed. Exiting.")
        sys.exit(1)

    # Create UI
    ui = VoiceEnhancedTravelAgentUI()
    await ui.initialize_chat_history()
    interface = ui.create_interface()

    # Launch
    print("🌍 Launching voice-enabled travel concierge at http://localhost:7860")
    print("📝 Tip: Enable 'Show Agent Reasoning' to see chain-of-thought explanations")
    interface.queue(max_size=10).launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )


if __name__ == "__main__":
    asyncio.run(main())
