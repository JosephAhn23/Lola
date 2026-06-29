# ✅ AI Travel Concierge Demo - Setup Checklist

## What's Been Done For You ✅

- [x] **Repo cloned** to `/Users/josephahn/Downloads/lola`
- [x] **Python environment** set up with `uv sync --python 3.13`
- [x] **Dependencies installed** (all project packages ready)
- [x] **Seed data customized** with 4 personas:
  - Mark (cold start, no preferences)
  - Alex_Budget_Backpacker (cost-conscious)
  - Samantha_Luxury_Traveler (luxury business traveler)
  - Shreya (original, outdoor adventure + Delta preference)
- [x] **.env file created** (template ready)
- [x] **Documentation generated:**
  - `DEMO_SETUP.md` - Full setup guide
  - `DEMO_QUICK_REFERENCE.md` - Quick reference + demo script
  - `SETUP_CHECKLIST.md` - This file

---

## What You Need to Do (Before Running the Demo)

### 1. Get Your API Keys (10 minutes)

- [ ] **OpenAI API Key**
  - Go to: https://platform.openai.com/account/api-keys
  - Create new API key (format: `sk-...`)
  - Copy the key

- [ ] **Tavily API Key**
  - Go to: https://tavily.com
  - Sign up (free)
  - Create API key
  - Copy the key

- [ ] **Azure OpenAI Setup** (Required—this repo uses Azure)
  - Go to: https://portal.azure.com
  - Sign in (free trial available)
  - Create "Azure OpenAI" resource
  - Deploy model "gpt-4o-mini" or "gpt-4"
  - Note your:
    - **Endpoint:** `https://your-resource-name.openai.azure.com/`
    - **API Key:** From Keys section
    - **Deployment name:** What you named your deployment (e.g., "gpt-4o-mini")

### 2. Update .env File (5 minutes)

Edit `.env` in the project root:

```bash
# Navigate to project
cd /Users/josephahn/Downloads/lola

# Open .env in your editor
nano .env
# or use VS Code: code .env
```

Fill in these values:

```env
# ===== AZURE OPENAI (Required) =====
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-openai-key-here
AZURE_OPENAI_API_VERSION=2024-12-01
OPENAI_API_VERSION=2024-12-01

# ===== OR Standard OpenAI (Alternative) =====
OPENAI_API_KEY=sk-your-openai-key-here

# ===== TAVILY SEARCH =====
TAVILY_API_KEY=your-tavily-key-here

# ===== MODELS & MEMORY =====
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Your Azure deployment name
MEM0_CLOUD=false                # Use local Mem0 with Redis
MEM0_MODEL=gpt-4o-mini
MEM0_EMBEDDING_MODEL=text-embedding-3-small

# ===== REDIS (Local Docker) =====
REDIS_URL=redis://localhost:6379

# ===== SERVER =====
SERVER_PORT=7860
SHARE=false
```

Save and exit (Ctrl+X in nano, then Y to confirm)

### 3. Start Redis (2 minutes)

```bash
# Start Redis container
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# Verify it's running
docker ps | grep redis-travel
# Should show: redis-travel container
```

### 4. Run the Demo App (2 minutes)

```bash
# Navigate to project
cd /Users/josephahn/Downloads/lola

# Activate environment and run
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv run gradio_app.py
```

The app will:
- Seed user memories from `context/seed.json`
- Connect to Redis
- Initialize Mem0 providers
- Open browser to `http://localhost:7860`

### 5. Test the App (5 minutes)

✅ When the app opens:

- [ ] See 4 user tabs: Mark, Alex_Budget_Backpacker, Samantha_Luxury_Traveler, Shreya
- [ ] Can switch between tabs
- [ ] Chat area works (left panel)
- [ ] Tool logs visible (right panel)

✅ Test a quick query:

```
Switch to Mark tab
Type: "I want to visit a place known for bears."
Press Enter

Expected:
- Agent responds with understanding
- Right panel shows activity/logs
- No errors in terminal
```

---

## Demo Flow (When Ready)

Open `DEMO_QUICK_REFERENCE.md` and follow the script:

**~20 minutes total:**
- 5 min: Mark cold-start (shows agent learning preferences)
- 6 min: Samantha luxury (shows Mem0 personalization)
- 4 min: Alex budget (shows alternative persona)
- 5 min: Q&A + talking points

---

## Files Reference

| File | Purpose |
|------|---------|
| `.env` | Your configuration (API keys, model names) |
| `context/seed.json` | Seeded user preferences (Mark, Shreya, Alex, Samantha) |
| `agent.py` | Core agent logic + tools (search_logistics, search_general, generate_calendar_ics) |
| `gradio_app.py` | Web UI (Gradio) |
| `config.py` | Configuration management |
| `DEMO_SETUP.md` | Detailed setup guide |
| `DEMO_QUICK_REFERENCE.md` | Demo script + talking points |

---

## Troubleshooting

### "Module not found" error
```bash
# Make sure you're using uv properly:
source ~/.local/bin/env
uv run gradio_app.py
```

### "Redis connection refused"
```bash
# Check if Redis is running:
docker ps | grep redis-travel

# If not, start it:
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# If the name already exists:
docker rm redis-travel
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

### "OpenAI API key invalid"
- Check it starts with `sk-`
- Make sure you copied the entire key
- Verify it's from https://platform.openai.com, not Azure

### "Azure OpenAI error"
- Verify endpoint doesn't have `/openai/v1` at the end
- Double-check deployment name matches Azure
- API version should be `2024-12-01` or later

### "Mem0 error" / "Vector store error"
- This means Redis isn't running
- Start Redis: `docker run --name redis-travel -p 6379:6379 -d redis:8.0.3`
- Restart the app

---

## Quick Commands

```bash
# Start everything
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
uv run gradio_app.py

# Stop everything
# In the terminal: Ctrl+C
docker stop redis-travel

# Clear all Redis data (wipes chat history)
make redis-clear

# Check app is running
curl http://localhost:7860

# View logs in real-time
# Logs print to terminal where uv run is running
```

---

## Time Budget

| Step | Time |
|------|------|
| Get API keys | 10 min |
| Update .env | 5 min |
| Start Redis | 2 min |
| Run app | 2 min |
| Test app | 5 min |
| **Total Setup** | **~25 min** |
| **Demo Flow** | **~20 min** |
| **Total Time** | **~45 min** |

---

## Success Criteria

You're ready to demo when:

- [x] API keys obtained (OpenAI, Tavily, Azure OpenAI)
- [x] .env file filled in
- [x] Redis running (`docker ps` shows redis-travel)
- [x] App launches without errors
- [x] Can switch between 4 user personas
- [x] Tool logs visible in right panel
- [x] Chat works (can type and get responses)

---

## For Your Interview with Lola

**Story to tell:**
> "This is a personalized AI travel agent with dual-layer memory. It remembers your preferences long-term (Mem0 + embeddings), uses real-time web search for flights and hotels, and exports itineraries to your calendar. Each user gets isolated memory, so the same agent personalizes differently for luxury vs. budget travelers."

**Key differentiators:**
1. Per-user preference memory (Mem0)
2. Scoped tool use (logistics vs. general search)
3. Calendar export (actionable output)
4. Real-time search (not hallucinated data)

**Demo duration:** 20 minutes (setup separate)

---

## Next Steps

1. **Today:** Get API keys and update .env ✅
2. **Before demo:** Run setup checklist
3. **Demo day:** Follow DEMO_QUICK_REFERENCE.md script
4. **Question time:** Use talking points from DEMO_SETUP.md

---

Good luck with your demo! You've got this. 🚀

Questions? Check the README.md or DEMO_SETUP.md.

