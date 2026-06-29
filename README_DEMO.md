# 🎯 Your AI Travel Concierge Demo - Setup Summary

## ✨ What's Ready For You

Your demo repository is now fully configured with:

### 1. **Four Personas** (in `context/seed.json`)
- **Mark** — Cold-start user (no prior preferences)
- **Alex_Budget_Backpacker** — Cost-conscious traveler
- **Samantha_Luxury_Traveler** — C-suite executive
- **Shreya** — Outdoor adventurer (original persona)

Each has pre-loaded memory that the agent will use to personalize recommendations.

### 2. **Three Core Tools** (in `agent.py`)
- `search_logistics()` — Flights, hotels, transport (Expedia, Kayak, Booking.com)
- `search_general()` — Activities, attractions, dining, events (open web)
- `generate_calendar_ics()` — Export itinerary to .ics calendar format

### 3. **Complete Documentation**
- **DEMO_SETUP.md** — Full step-by-step guide with Azure setup
- **DEMO_QUICK_REFERENCE.md** — 20-minute demo script with talking points
- **SETUP_CHECKLIST.md** — Pre-demo checklist and troubleshooting
- **This file** — Overview and next steps

---

## 🚀 Next Steps (In Order)

### Step 1: Get Your API Keys (10 minutes)

You need three API keys:

#### OpenAI API Key
- Visit: https://platform.openai.com/account/api-keys
- Create a new API key (starts with `sk-`)
- Copy it somewhere safe

#### Tavily API Key
- Visit: https://tavily.com
- Sign up (free tier works)
- Create an API key
- Copy it

#### Azure OpenAI (Required - This repo uses Azure)
- Visit: https://portal.azure.com (free trial available)
- Create an "Azure OpenAI" resource
- Deploy a model (I recommend "gpt-4o-mini" for cost)
- Note your:
  - **Endpoint URL:** `https://your-resource.openai.azure.com/`
  - **API Key:** From the Keys & Endpoints section
  - **Deployment name:** What you called your model

### Step 2: Update Your .env File (5 minutes)

Edit `.env` in the project root with your keys:

```bash
cd /Users/josephahn/Downloads/lola
nano .env
```

Replace these values:

```env
# Azure OpenAI (Required)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_API_VERSION=2024-12-01
OPENAI_API_VERSION=2024-12-01

# Tavily Search
TAVILY_API_KEY=your-tavily-key

# Model names
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Your Azure deployment name
```

### Step 3: Start Redis (2 minutes)

```bash
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

Verify it's running:
```bash
docker ps | grep redis-travel
```

### Step 4: Launch the App (2 minutes)

```bash
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv run gradio_app.py
```

The app will open at `http://localhost:7860`

### Step 5: Run Your Demo (20 minutes)

Open **DEMO_QUICK_REFERENCE.md** and follow the three demo scenarios:

1. **Mark** (cold start) — Shows agent learning context
2. **Samantha** (luxury) — Shows Mem0 personalization
3. **Alex** (budget) — Shows context-aware adaptation

Each scenario takes 4-8 minutes.

---

## 📋 Your Demo Talking Points

### "How does the agent remember preferences?"
The agent uses **Mem0 + Redis dual-layer memory:**
- **Short-term (chat):** Redis stores your last messages (~6-20 messages)
- **Long-term (facts):** Mem0 stores "Alex loves hostels" or "Samantha is vegetarian"
- When you start: seed.json loads into Mem0, so preferences are instantly available

### "Can it search real-time for flights?"
Yes! The agent uses **Tavily for real-time web search:**
- `search_logistics()` searches only booking sites (flights, hotels)
- `search_general()` searches the entire web (activities, dining)
- Results are fresh, not hallucinated

### "How is this different from ChatGPT?"
Three key differences:
1. **Memory:** ChatGPT forgets after the session. This agent remembers across sessions
2. **Tool use:** ChatGPT can't actually search or book. This agent finds real prices
3. **Personalization:** ChatGPT gives generic advice. This agent personalizes per user

### "Why dual-layer memory (Redis + Mem0)?"
- **Redis:** Fast, cheap chat history (for context within a session)
- **Mem0:** Semantic search with embeddings (for "related memories" across sessions)
- Together: You get context awareness + persistence

### "What if I want to change the model?"
Edit .env and change `TRAVEL_AGENT_MODEL` to your Azure deployment name. The agent will use whatever model you deployed.

---

## 📁 Project Structure

```
/Users/josephahn/Downloads/lola/
├── agent.py                      # Core agent logic + tools
├── config.py                     # Configuration (reads from .env)
├── gradio_app.py                 # Web UI
├── .env                          # Your API keys (UPDATE THIS)
├── context/
│   └── seed.json                # User personas + memories (CONFIGURED)
├── DEMO_SETUP.md                 # Full setup guide
├── DEMO_QUICK_REFERENCE.md       # Demo script + talking points
├── SETUP_CHECKLIST.md            # Pre-demo checklist
└── README_DEMO.md                # This file
```

---

## 🧠 Understanding the Three Tools

### Tool 1: `search_logistics()`
**Use:** Find flights, hotels, and transport

**Example calls:**
- "flights from JFK to LHR Dec 22-26"
- "hotels in Barcelona near Sagrada Familia"
- "train tickets Paris to Amsterdam"

**Output:** Real prices + URLs from Expedia, Kayak, Booking.com

---

### Tool 2: `search_general()`
**Use:** Find activities, attractions, neighborhoods, dining

**Example calls:**
- "things to do in Tokyo for first-time visitor"
- "vegetarian restaurants Barcelona"
- "best neighborhoods to stay in Lisbon"

**Output:** Web results + rich context

---

### Tool 3: `generate_calendar_ics()`
**Use:** Export itinerary to .ics calendar file

**Output:** Files saved to `assets/calendars/<USER_ID>/`

**Import into:** Apple Calendar, Google Calendar, Outlook, etc.

---

## ⏱️ Time Budget

| Step | Time |
|------|------|
| Get API keys | 10 min |
| Update .env | 5 min |
| Start Redis | 2 min |
| Launch app | 2 min |
| **Setup Total** | **~20 min** |
| **Demo (3 personas)** | **~20 min** |
| **Q&A / Talking Points** | **~10 min** |
| **Total Interview Time** | **~50 min** |

---

## ✅ Pre-Demo Checklist

Before you present to Lola:

- [ ] All API keys obtained and entered in .env
- [ ] Redis running (`docker ps` shows redis-travel)
- [ ] App launches without errors
- [ ] Can see 4 user tabs (Mark, Alex, Samantha, Shreya)
- [ ] Can switch between tabs
- [ ] Chat accepts input and gets responses
- [ ] Tool logs visible in right panel

---

## 🆘 Quick Troubleshooting

**"Redis connection refused"**
```bash
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

**"OpenAI API key invalid"**
- Make sure it starts with `sk-`
- Verify it's from https://platform.openai.com

**"Azure OpenAI error"**
- Endpoint should be `https://xxx.openai.azure.com/` (no `/openai/v1`)
- Deployment name must match your Azure deployment

**"Module not found"**
```bash
source ~/.local/bin/env
uv run gradio_app.py
```

**"Mem0 error"**
- Redis isn't running. Start it with the docker command above.

---

## 🎬 Example Demo Flow

### Demo with Samantha (Luxury Traveler)

**Samantha's pre-loaded preferences:**
- C-suite executive, NYC-based
- Marriott Platinum Elite, United 1K
- Wants business class flights, 5-star hotels, Michelin dining

**Demo script:**

```
1. "I need a 4-day business trip to London in July."
   
   → Agent instantly knows Samantha's preferences
   → Looks up luxury hotels + business class flights
   → Right panel shows Mem0 retrieval: "Samantha = executive, Marriott Platinum"

2. "Can you find flights from JFK to LHR for July 15-19?"
   
   → Tool: search_logistics()
   → Output: Business class options from United (Samantha's airline)

3. "Recommend 5-star hotels near the British Museum."
   
   → Tool: search_logistics()
   → Output: Ritz, Savoy, Claridge's (not budget chains)
   → Agent remembers Samantha won't accept 3-star

4. "Generate my itinerary and calendar."
   
   → Tool: generate_calendar_ics()
   → Output: .ics file created
   → Click "Open Calendar" to view

🎯 Wow factor: Agent adapted to Samantha's luxury preferences without her stating them!
```

---

## 🚀 You're Ready!

Everything is configured. Just:
1. ✅ Get API keys (today)
2. ✅ Update .env
3. ✅ Start Redis
4. ✅ Launch app
5. ✅ Run demo from DEMO_QUICK_REFERENCE.md

Your demo shows:
- ✅ Personalized AI agent (Mem0 memory)
- ✅ Real-time tool use (search + calendar)
- ✅ Per-user isolation (3 different personas)
- ✅ Interview-ready talking points

**Total time to demo readiness:** ~30 minutes

---

## Questions?

Check these files in order:
1. **DEMO_QUICK_REFERENCE.md** — Quick answers + demo script
2. **DEMO_SETUP.md** — Detailed explanations
3. **SETUP_CHECKLIST.md** — Troubleshooting
4. **README.md** — Original project docs

---

## Good Luck! 🎉

You've got everything you need. This is an impressive demo that shows:
- Advanced agentic architecture
- Memory management at scale
- Tool use for real value
- Personalization that actually works

Go show Lola what you can build! 🚀

