# 🎤 Voice-Enabled Travel Concierge - Setup Guide

**This guide takes you from zero to a fully working voice demo in ~30 minutes.**

---

## What You're Getting

✅ **Speech-to-Text:** OpenAI Whisper (runs locally, no API costs)  
✅ **Text-to-Speech:** pyttsx3 (offline, no internet required)  
✅ **Chain-of-Thought:** "Show Reasoning" button for transparency  
✅ **Three Demo Personas:** Mark (cold start), Samantha (luxury), Alex (budget)  
✅ **Complete Demo Script:** DEMO_SCRIPT_VOICE.md with exact queries and expected responses  

---

## Prerequisites

- Python 3.13+ (already installed)
- Docker (already installed)
- API keys: OpenAI, Tavily, Azure OpenAI (from earlier setup)
- Redis running locally (Docker)
- Microphone and speaker (for voice demo)

---

## Step 1: Update Dependencies (5 min)

The voice features require three new libraries:

```bash
cd /Users/josephahn/Downloads/lola

# View what's being added:
cat pyproject.toml | grep -A 3 "dependencies"
```

The new dependencies are:
```
"openai-whisper>=20231117"  # Speech-to-text (downloads ~140MB model on first run)
"pyttsx3>=2.90"             # Text-to-speech (offline)
"soundfile>=0.12.1"         # Audio file handling
```

**Install new dependencies:**

```bash
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv sync --python 3.13
```

This will take 2-3 minutes as it downloads Whisper models.

---

## Step 2: Verify Voice Libraries (2 min)

```bash
source ~/.local/bin/env
uv run python -c "import whisper; print('✅ Whisper available')"
uv run python -c "import pyttsx3; print('✅ pyttsx3 available')"
uv run python -c "from voice import get_transcriber, get_synthesizer; print('✅ Voice module ready')"
```

You should see three ✅ messages.

---

## Step 3: Test Whisper (First Run Only)

The first time you run Whisper, it downloads the model (~140MB). Do this now:

```bash
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

uv run python << 'EOF'
from voice import get_transcriber
transcriber = get_transcriber(model_size="base")
print("✅ Whisper model loaded and cached")
EOF
```

**Output:**
```
🧠 Loading Whisper base model (may take 30s on first run)...
✅ Whisper base loaded
✅ Whisper model loaded and cached
```

Subsequent runs will use the cached model (fast).

---

## Step 4: Verify Microphone (2 min)

Test your microphone works with Gradio:

```bash
source ~/.local/bin/env

uv run python << 'EOF'
import gradio as gr

def test_audio(audio):
    if audio:
        return f"✅ Audio received: {audio}"
    return "❌ No audio"

interface = gr.Interface(
    fn=test_audio,
    inputs=gr.Audio(sources=["microphone"]),
    outputs="text"
)
interface.launch()
EOF
```

A Gradio interface will open. Click the microphone button, speak "Hello", and verify it records. Then press Ctrl+C to exit.

---

## Step 5: Start Redis (If Not Already Running)

```bash
# Check if Redis is running
docker ps | grep redis-travel

# If not, start it:
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# Verify:
docker exec redis-travel redis-cli ping
# Should print: PONG
```

---

## Step 6: Launch the Voice-Enabled App

```bash
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

uv run gradio_app_voice.py
```

**Expected output:**
```
🚀 Initializing Voice-Enhanced AI Travel Concierge...
✅ OpenAI API key configured
✅ All dependencies validated
🌍 Launching voice-enabled travel concierge at http://localhost:7860
📝 Tip: Enable 'Show Agent Reasoning' to see chain-of-thought explanations
```

The app opens at: `http://localhost:7860`

---

## Step 7: Test Voice I/O (5 min)

### Test Speech-to-Text:
1. Click the 🎤 microphone button in the app
2. Speak clearly: "I want to visit Tokyo"
3. Release the button
4. You should see: `✅ Transcribed: I want to visit Tokyo`

### Test Text-to-Speech:
1. Type in the chat: "Hello, this is a test"
2. Send the message
3. The agent responds
4. You should hear audio playing (🔊 speaker icon)

### Test Agent Reasoning:
1. Enable the checkbox: "💭 Show Agent Reasoning"
2. Ask the agent a question
3. In the response, you should see the agent's reasoning before the final answer

---

## Step 8: Run the Demo Script

Open **DEMO_SCRIPT_VOICE.md** and follow the three scenarios:

1. **Scenario 1: Mark (Cold Start)** — 6 minutes
   - No seeded preferences, agent learns through questions
   
2. **Scenario 2: Samantha (Luxury)** — 6 minutes
   - Pre-loaded luxury preferences, agent personalizes automatically
   
3. **Scenario 3: Alex (Budget)** — 4 minutes
   - Pre-loaded budget preferences, different personalization

Each scenario has exact queries and expected responses.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                Gradio Web UI                             │
│  (gradio_app_voice.py)                                   │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 🎤 Voice Input (Microphone)                      │  │
│  │   → Audio file (.wav)                            │  │
│  │   → Sent to voice.py:transcribe_audio()          │  │
│  └──────────────────────────────────────────────────┘  │
│                    ↓                                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │ Whisper STT (voice.py)                           │  │
│  │   → Model: openai-whisper (base or small)        │  │
│  │   → Output: Transcribed text                     │  │
│  └──────────────────────────────────────────────────┘  │
│                    ↓                                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │ Chat Agent (agent.py)                            │  │
│  │   → Input: User message (text or transcribed)    │  │
│  │   → Tools: search_logistics, search_general      │  │
│  │   → Memory: Mem0 (long-term) + Redis (short)     │  │
│  │   → Output: Assistant response                   │  │
│  └──────────────────────────────────────────────────┘  │
│                    ↓                                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │ pyttsx3 TTS (voice.py)                           │  │
│  │   → Text: Agent's response                       │  │
│  │   → Output: Audio file (.wav)                    │  │
│  └──────────────────────────────────────────────────┘  │
│                    ↓                                     │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 🔊 Voice Output (Speaker)                        │  │
│  │   → Audio plays to user                          │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘

External Services:
├── Azure OpenAI (gpt-4o-mini) - Agent LLM
├── Tavily Search - Real-time flight/hotel search
├── Mem0 Cloud or Redis - Long-term memory
└── Redis - Short-term chat history
```

---

## Troubleshooting

### Whisper Download Hangs
```bash
# Increase timeout and show progress
export TORCH_CUDA_ARCH_LIST=""  # Prevents CUDA compilation
uv run python -c "import whisper; whisper.load_model('base')"
```

### Microphone Permission Denied (Chrome/Firefox)
1. Go to browser settings
2. Privacy & Security → Microphone
3. Add `localhost:7860` to allowed list
4. Refresh the app

### "No audio provided" in Transcription Status
- Ensure microphone is connected and has input level
- Test with system audio settings first
- Try clicking the mic button again

### Audio Output Not Playing
- Check speaker volume (not muted)
- Check browser audio permissions
- Try opening browser console (F12) for error messages

### Whisper Model Too Large
- Use smaller model: `model_size="tiny"` or `"small"`
- But accuracy decreases; trade-off between speed and quality

```bash
# In voice.py, change:
_transcriber = VoiceTranscriber("tiny")  # Faster, lower accuracy
_transcriber = VoiceTranscriber("base")  # Balanced (default)
_transcriber = VoiceTranscriber("small") # Higher accuracy
```

### TTS Sounds Robotic
- Adjust speaking rate in voice.py:
```python
synthesizer = VoiceSynthesizer(rate=150, volume=0.9)  # Default
synthesizer = VoiceSynthesizer(rate=120, volume=0.9)  # Slower, clearer
synthesizer = VoiceSynthesizer(rate=180, volume=0.9)  # Faster
```

### "Mem0 error" During Seeding
- Check Redis is running: `docker ps | grep redis`
- Verify REDIS_URL in .env: `REDIS_URL=redis://localhost:6379`
- Restart Redis: `docker stop redis-travel && docker run --name redis-travel -p 6379:6379 -d redis:8.0.3`

---

## Voice Demo Best Practices

### For Better Transcription:
- **Speak clearly** (Whisper works best with clear pronunciation)
- **Avoid background noise** (quiet room = better results)
- **Short phrases** (10-30 seconds = best; 60+ seconds = lower accuracy)
- **English primarily** (Whisper supports other languages, specify if needed)

### For Better TTS:
- **Shorter responses** work best (agent's responses automatically truncated to 200 chars)
- **Test speaker volume** beforehand
- **Close other audio apps** to avoid interference

### Interview Tips:
- **Practice once before demo** (so you know the flow)
- **Have backup text mode** (if microphone fails, fall back to typing)
- **Show the "reasoning" toggle** (demonstrates transparency)
- **Explain the memory split** (Redis + Mem0, not just vector search)

---

## Performance Targets

| Component | Expected Time |
|-----------|----------------|
| Whisper transcription (10 sec audio) | 2-3 seconds |
| Agent response (simple query) | 3-5 seconds |
| Agent response (with tool call) | 8-15 seconds |
| TTS generation (20 words) | 1-2 seconds |
| Total loop (speak → transcribe → respond → speak) | 15-25 seconds |

---

## File Structure

```
/Users/josephahn/Downloads/lola/
├── voice.py                    ← Speech-to-text + TTS module
├── gradio_app_voice.py        ← Voice-enabled UI (replaces gradio_app.py)
├── agent.py                    ← Core agent (unmodified)
├── config.py                   ← Configuration
├── DEMO_SCRIPT_VOICE.md       ← Your demo script (use this!)
├── VOICE_SETUP.md             ← This file
├── context/seed.json           ← 4 personas (Mark, Samantha, Alex, Shreya)
└── assets/
    └── calendars/             ← Generated .ics files per user
```

---

## Next Steps

1. ✅ Install voice dependencies (uv sync)
2. ✅ Test Whisper model download
3. ✅ Verify microphone
4. ✅ Start Redis
5. ✅ Launch gradio_app_voice.py
6. ✅ Test voice I/O
7. ✅ Open DEMO_SCRIPT_VOICE.md
8. ✅ Practice the three scenarios
9. 🎤 **Demo time!**

---

## Quick Start (After Initial Setup)

Every time you want to demo:

```bash
# Terminal 1: Start Redis
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# Terminal 2: Launch app
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv run gradio_app_voice.py
```

Then open http://localhost:7860 and follow DEMO_SCRIPT_VOICE.md.

---

## Estimated Time Budget

| Task | Time |
|------|------|
| Install dependencies | 5 min |
| Test Whisper download | 5 min |
| Test microphone | 2 min |
| Start Redis | 1 min |
| Launch app | 2 min |
| **Setup Total** | **15 min** |
| **Demo (3 scenarios)** | **20 min** |
| **Q&A** | **5-10 min** |
| **Total Interview** | **40-45 min** |

---

Good luck! 🎤🚀

For detailed demo flows, open **DEMO_SCRIPT_VOICE.md**.

