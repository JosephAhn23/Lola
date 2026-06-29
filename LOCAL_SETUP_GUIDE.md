# 🌐 100% Local AI Travel Concierge Setup

**Status:** No APIs, no cloud costs, runs completely offline.

---

## Prerequisites

✅ You have:
- Mac with Apple Silicon
- Ollama installed with `gpt-oss:20b` model
- Docker Desktop running
- Python 3.11+ and `uv`

---

## 🚀 Quick Start (5 minutes)

### Terminal 1: Start Redis

```bash
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

**Verify:**
```bash
docker ps | grep redis-travel
```

### Terminal 2: Start Ollama

```bash
ollama serve
```

**In another tab, pull the model if needed:**
```bash
ollama pull gpt-oss:20b
```

### Terminal 3: Test the Setup

```bash
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

# Test everything works
uv run test_local.py
```

**Expected output:**
```
✅ Environment configured
✅ All local services are ready!
✅ Ollama responded successfully!
✅ Redis is working!
✅ ALL TESTS PASSED!
```

### Terminal 4: Launch the App

```bash
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
uv run gradio_app_local.py
```

**Expected output:**
```
✅ Local mode active • Ollama ready
🚀 Starting Local Travel Concierge
✅ All systems ready!
📖 Open http://localhost:7860 in your browser
```

---

## 🌐 Access the App

**Open your browser to:**
```
http://localhost:7860
```

**Try these queries:**
1. "Plan a weekend trip from Toronto to Montreal"
2. "What are fun activities in Tokyo in cherry blossom season?"
3. "How much does a trip to Barcelona usually cost?"

---

## 📊 What's Running Locally

| Component | Port | Purpose |
|-----------|------|---------|
| **Ollama** | `11434` | LLM inference (gpt-oss:20b) |
| **Redis** | `6379` | Memory & chat history |
| **Gradio UI** | `7860` | Web interface |

---

## ✅ Verification Checklist

- [ ] Redis running: `docker ps | grep redis-travel`
- [ ] Ollama serving: `curl http://localhost:11434/api/tags`
- [ ] test_local.py passes
- [ ] Gradio opens at http://localhost:7860
- [ ] Can send message and get response

---

## 🛑 Stopping Everything

```bash
# Stop Ollama (Ctrl+C in Terminal 2)
# Stop Gradio (Ctrl+C in Terminal 4)

# Stop Redis
docker stop redis-travel
docker rm redis-travel
```

---

## 💡 Architecture

```
User Browser (http://localhost:7860)
    ↓
Gradio UI (gradio_app_local.py)
    ↓
Local LLM (Ollama @ localhost:11434)
    ↓
Local Memory (Redis @ localhost:6379)
```

**Zero external dependencies. 100% offline once running.**

---

## Troubleshooting

### Ollama not responding
```bash
# Check if Ollama is running
ps aux | grep ollama

# Start it
ollama serve

# Check model is loaded
ollama list
```

### Redis connection error
```bash
# Check if running
docker ps | grep redis-travel

# Start it
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

### Gradio won't start
```bash
# Check if port is in use
lsof -i :7860

# Kill and retry
pkill -f gradio_app_local
uv run gradio_app_local.py
```

---

## 🎉 Done!

You now have a completely local, offline AI travel concierge with **zero API costs and zero cloud dependencies**.

Enjoy! 🚀
