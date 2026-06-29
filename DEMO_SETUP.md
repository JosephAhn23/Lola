# 🚀 AI Travel Concierge Demo Setup Guide

## Quick Start (15 minutes)

### Prerequisites Checklist
- ✅ Python 3.13+ installed
- ✅ Docker installed and running
- ✅ Redis instance (we'll start one locally)
- ✅ OpenAI API key (`sk-...` format)
- ✅ Tavily API key (free tier OK)
- ✅ Azure OpenAI endpoint (required by this repo)

---

## Step 1: Environment Setup (Already Done ✅)
```bash
# uv is installed at ~/.local/bin/uv
# Python environment synced with: uv sync --python 3.13
source $HOME/.local/bin/env
```

## Step 2: Get Your API Keys

### OpenAI API Key
1. Go to https://platform.openai.com/account/api-keys
2. Create a new API key (format: `sk-...`)
3. Copy the key

### Tavily API Key (Free for demo)
1. Go to https://tavily.com
2. Sign up (free)
3. Create an API key
4. Copy the key

### Azure OpenAI Setup (Required for this repo)
This repo uses Azure OpenAI, which means you need:
1. Azure Subscription (free tier available at https://azure.microsoft.com/free/)
2. Create an Azure OpenAI resource
3. Deploy a model (`gpt-4` or `gpt-4o-mini`)
4. Get your endpoint URL and deployment name

**Quick Azure setup:**
```
1. Go to https://portal.azure.com
2. Create "Azure OpenAI" resource
3. Deploy model "gpt-4o-mini" (cheapest)
4. Note your:
   - Endpoint: https://your-resource-name.openai.azure.com/
   - Deployment name: gpt-4o-mini
   - API Key: (shown in Keys section)
   - API Version: 2024-12-01
```

---

## Step 3: Update .env File

```bash
# Edit .env with your actual keys
nano .env  # or use your editor
```

Replace the following:

```env
# Azure OpenAI Configuration (REQUIRED)
AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-openai-key
AZURE_OPENAI_API_VERSION=2024-12-01
OPENAI_API_VERSION=2024-12-01

# Standard OpenAI Key (alternative)
OPENAI_API_KEY=sk-your-openai-key

# Tavily Search
TAVILY_API_KEY=your-tavily-key

# Model Configuration
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Your Azure deployment name
MEM0_CLOUD=false                # Use local Mem0 with Redis
MEM0_MODEL=gpt-4o-mini
MEM0_EMBEDDING_MODEL=text-embedding-3-small

# Redis (local Docker)
REDIS_URL=redis://localhost:6379

# Server
SERVER_PORT=7860
SHARE=false
```

---

## Step 4: Start Redis

```bash
# Start Redis Docker container
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# Verify Redis is running
docker ps | grep redis-travel

# To stop later:
# docker stop redis-travel
# docker rm redis-travel
```

---

## Step 5: Run the Demo

```bash
# Activate uv environment
source $HOME/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

# Run the Gradio app
uv run gradio_app.py
```

The app will open automatically at `http://localhost:7860`

---

## Demo Flow (20 minutes)

### Option A: Cold Start User (Mark) - No Prior Preferences
**This shows the agent's ability to ask clarifying questions and build context.**

```
1. Query: "I like bears and the places where bears can be found."
   → Agent notes preference for bear-viewing destinations

2. Query: "I think Christmas is quite magical and I enjoy winter wonderland villages."
   → Agent combines bear habitat + winter wonderland preference

3. Query: "What's a place to visit that I might like?"
   → Agent searches for destinations: Alaskan/Canadian bear lodges, or Alpine Christmas markets
   → Uses search_general() for destination research

4. Query: "Can you give me a solid 3-day itinerary based on online recommendations? For what to do in [Location]"
   → Agent calls search_general("3-day itinerary activities in [location]")

5. Query: "Okay, can you recommend a flight and hotel? I live in [Your City] and I'm going to leave on 22nd December and will return 26th December."
   → Agent calls search_logistics() with date constraints
   → Shows price optimization for flights/hotels

6. Query: "Give me the calendar."
   → Agent calls generate_calendar_ics()
   → Exports to assets/calendars/Mark/
   → Click "Open Calendar" to view .ics file
```

### Option B: Seeded User (Samantha_Luxury_Traveler) - Known Preferences
**This shows Mem0 long-term memory in action.**

```
1. Query: "I need a 4-day business trip to London next month. I prefer Michelin-starred dining and luxury hotels."
   → Agent instantly retrieves memory: "Samantha = executive, Marriott Platinum, United 1K, Amex Centurion"
   → Agent tailors search to luxury properties + fine dining
   → Uses search_logistics() for 5-star hotel chains (Ritz, Savoy, Claridge's)

2. Query: "Can you find flights from JFK to LHR for July 15-19?"
   → Agent calls search_logistics("JFK to LHR flights July 15-19")
   → Filters for business class options
   → Shows United Airlines first (per Samantha's preference)
```

### Option C: Budget Backpacker (Alex_Budget_Backpacker) - Cost-Conscious
**This demonstrates context-aware personalization.**

```
1. Query: "I want to backpack through Southeast Asia in December. What's a good itinerary?"
   → Agent retrieves memory: "Alex = budget backpacker, hostels, street food, free activities"
   → Uses search_general() for cheapest destinations (Thailand/Vietnam timing)
   → Recommends Chiang Mai (low cost), night trains instead of flights

2. Query: "Can you find cheap flights from Austin to Bangkok for Dec 1-15?"
   → Agent calls search_logistics() specifically for budget airlines
   → Shows Southwest, Spirit, or Asian budget carriers
```

---

## Understanding the Tools

### Tool 1: `search_logistics(query, start_date?, end_date?)`
**What it does:** Specialized web search for flights, hotels, transport

**Restricted sources:** Expedia, Kayak, Google Flights, Booking.com, Hotels.com

**Example calls:**
```
"flights from JFK to LHR Dec 22-26, nonstop preferred"
"hotels in Barcelona near Sagrada Familia, 4-star"
"train tickets Paris to Amsterdam August 15-17"
```

### Tool 2: `search_general(query)`
**What it does:** Open web search for activities, attractions, neighborhoods, dining

**Example calls:**
```
"best neighborhoods to stay in Tokyo for first-time visitor"
"vegetarian restaurants Barcelona"
"things to do in Lisbon in June, outdoor activities"
```

### Tool 3: `generate_calendar_ics(events)`
**What it does:** Export finalized itinerary to `.ics` calendar file

**Output location:** `assets/calendars/<USER_ID>/`

**Example:** After confirming a full itinerary, ask "Give me the calendar" and the agent generates an .ics file you can import into Apple Calendar, Google Calendar, or Outlook.

---

## UI Features

### Top Panel
- **User Tabs**: Switch between Mark, Shreya, Alex_Budget_Backpacker, Samantha_Luxury_Traveler
- **Clear Chat**: Wipe short-term history (Redis) for current user only
- **Open Calendar**: Browse saved .ics files for current user

### Left Panel
- **Chat area**: Ask travel questions

### Right Panel
- **Live agent events**: Watch tool calls in real-time
- **Tool logs**: See search queries and results

---

## Troubleshooting

### "Redis connection refused"
```bash
# Verify Redis is running:
docker ps | grep redis-travel

# If not, restart it:
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

### "OpenAI API key invalid"
- Check it starts with `sk-`
- Verify it's from https://platform.openai.com (not Azure)

### "Azure OpenAI error"
- Verify endpoint URL (should be `https://xxx.openai.azure.com/`)
- Check deployment name matches your Azure model
- Verify API version is `2024-12-01` or later

### "Mem0 error when seeding"
- Check MEM0_CLOUD=false
- Ensure Redis is running (it stores embeddings locally)

---

## Key Takeaways for Your Interview

1. **Dual-layer memory**
   - Short-term: Redis-backed chat history
   - Long-term: Mem0 + vector embeddings (remember preferences across sessions)

2. **Scoped search**
   - Logistics: Restricted to booking sites (flights/hotels)
   - General: Open web search for inspiration/activities

3. **Time-aware planning**
   - Agent asks for dates and adjusts recommendations
   - Searches consider seasonality and availability

4. **Personalization at scale**
   - Per-user Mem0 contexts isolate preferences
   - Same query yields different results for different users

5. **Calendar integration**
   - Final output is calendar-ready (.ics format)
   - Users can import into any calendar app

---

## Model Configuration

To change the model used by the agent:

```bash
# In .env, change:
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Azure deployment name

# For cost optimization, use:
TRAVEL_AGENT_MODEL=gpt-4o-mini  # ~10x cheaper than gpt-4
```

**Cost note:** For Mem0 embeddings, it uses `text-embedding-3-small` (cheap: $0.02 per 1M tokens).

---

## Next Steps

1. ✅ Set up API keys (OpenAI, Tavily, Azure OpenAI)
2. ✅ Update .env file
3. ✅ Start Redis: `docker run --name redis-travel -p 6379:6379 -d redis:8.0.3`
4. ✅ Run app: `source ~/.local/bin/env && uv run gradio_app.py`
5. ✅ Test all three personas
6. 🚀 Demo to Lola team!

Good luck! 🎉

