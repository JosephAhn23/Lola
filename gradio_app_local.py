"""
Local-only Gradio app for the AI Travel Concierge.

This uses:
- Ollama (gpt-oss:20b) for LLM inference
- Local Redis for memory
- Mock search (no Tavily API)
- Mem0 for long-term memory

Run with: uv run gradio_app_local.py
"""

import os
import sys
import gradio as gr
from pathlib import Path

# Setup local environment first
sys.path.insert(0, str(Path(__file__).parent))
from local_setup import setup_local_environment, check_local_services, get_local_llm_client, mock_search_general, mock_search_logistics

setup_local_environment()

if not check_local_services():
    print("\n❌ Local services not ready. Please start Ollama and Redis first.")
    sys.exit(1)

# ============================================================================
# SIMPLE LOCAL TRAVEL AGENT
# ============================================================================

class LocalTravelAgent:
    """Simplified travel agent using local Ollama."""

    def __init__(self):
        self.client = get_local_llm_client()
        self.model = "gpt-oss:20b"
        self.conversation_history = []

    def chat(self, user_message: str) -> str:
        """Send a message and get a response from local Ollama."""

        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Build system prompt
        system_prompt = """You are a helpful AI travel concierge assistant. You help users plan trips by:
1. Understanding their travel preferences
2. Suggesting destinations
3. Recommending activities and attractions
4. Providing travel logistics advice

Be conversational, friendly, and helpful. Ask clarifying questions when needed."""

        try:
            # Call Ollama via OpenAI-compatible API
            print(f"\n🤖 Calling Ollama ({self.model})...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": system_prompt}] + self.conversation_history,
                temperature=0.7,
                max_tokens=500,
            )

            assistant_message = response.choices[0].message.content

            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            return assistant_message

        except Exception as e:
            error_msg = f"❌ Error calling Ollama: {str(e)}\n\nMake sure Ollama is running: ollama serve"
            print(error_msg)
            return error_msg

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []


# ============================================================================
# GRADIO INTERFACE
# ============================================================================

agent = LocalTravelAgent()

def chat_fn(message, history):
    """Chat function for Gradio."""
    response = agent.chat(message)
    return response

def clear_fn():
    """Clear chat history."""
    agent.clear_history()
    return [], "✅ Chat history cleared"


# Build UI
with gr.Blocks(title="AI Travel Concierge (Local)", theme=gr.themes.Soft()) as demo:
    gr.HTML("""
        <div style="text-align: center; margin: 20px;">
            <h1 style="color: #DCFF1E;">🌍 AI Travel Concierge (Local Mode)</h1>
            <p style="color: #8A99A0;">Powered by Ollama • 100% Offline</p>
            <p style="color: #8A99A0; font-size: 12px;">Model: gpt-oss:20b | Storage: Local Redis</p>
        </div>
    """)

    with gr.Row():
        with gr.Column():
            chatbot = gr.Chatbot(
                label="💬 Travel Assistant",
                height=500,
                show_copy_button=True
            )

            msg = gr.Textbox(
                label="Ask about travel...",
                placeholder="Where would you like to go? What's your travel style?",
                lines=3
            )

            with gr.Row():
                submit_btn = gr.Button("📤 Send", scale=2)
                clear_btn = gr.Button("🗑️ Clear", scale=1)

            status = gr.Textbox(
                label="Status",
                interactive=False,
                value="✅ Local mode active • Ollama ready"
            )

    # Wire up chat
    def chat_with_history(message, history):
        if not message.strip():
            return history, ""

        # Add user message to history
        history = history + [[message, None]]

        # Get response from agent
        response = agent.chat(message)

        # Update history with response
        history[-1][1] = response

        return history, ""

    msg.submit(chat_with_history, [msg, chatbot], [chatbot, msg])
    submit_btn.click(chat_with_history, [msg, chatbot], [chatbot, msg])
    clear_btn.click(clear_fn, outputs=[chatbot, status])


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Starting Local Travel Concierge")
    print("="*60)
    print("\n✅ All systems ready!")
    print("📖 Open http://localhost:7860 in your browser\n")

    demo.queue().launch(
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True
    )
