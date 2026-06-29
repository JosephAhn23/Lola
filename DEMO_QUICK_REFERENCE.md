# 🎯 Demo Quick Reference Card

## One-Time Setup (Do This Once)

```bash
# 1. Make sure Redis is running
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3

# 2. Verify your .env file has these (get keys from OpenAI, Tavily, Azure)
cat .env | grep OPENAI_API_KEY
cat .env | grep TAVILY_API_KEY
cat .env | grep AZURE_OPENAI

# 3. Start the app
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv run gradio_app.py
```

App opens at: `http://localhost:7860`

---

## Demo Script (20 minutes)

### Persona 1: Mark (Cold Start - No Prior Preferences)
**Goal:** Show agent asking clarifying questions and building context

```
1. "I like bears and the places where bears can be found."
   ↳ Watch: Agent extracts preference

2. "I think Christmas is magical and I enjoy winter wonderland villages."
   ↳ Watch: Agent combines preferences

3. "What's a place to visit that I might like?"
   ↳ Watch: Right panel shows search_general() calls
   ↳ Agent suggests: Alaskan bear lodge OR Alpine Christmas market

4. "Can you give me a 3-day itinerary? For what to do in [Location agent chose]"
   ↳ Watch: search_general() for activities
   ↳ Output: Day 1 / Day 2 / Day 3 breakdown

5. "Can you recommend flights and hotels? I live in Austin, leaving Dec 22, returning Dec 26."
   ↳ Watch: search_logistics() with date parameters
   ↳ Output: Flight options + Hotel recommendations

6. "Give me the calendar."
   ↳ Watch: generate_calendar_ics() runs
   ↳ Click "Open Calendar" button
   ↳ Output: .ics file in assets/calendars/Mark/
```

**Time:** ~8 minutes
**Wow factor:** Agent remembers context across messages without you repeating preferences

---

### Persona 2: Samantha_Luxury_Traveler (Seeded Preferences)
**Goal:** Show Mem0 long-term memory in action

**Pre-loaded preferences:**
- C-suite executive, NYC-based
- Marriott Platinum Elite, United 1K, Amex Centurion
- Wants luxury (5-star hotels, Michelin dining, business class)
- Values time efficiency ("concise plans")

```
1. "I need a 4-day business trip to London. Can you find Michelin restaurants and luxury hotels?"
   ↳ Watch: Agent instantly personalizes
   ↳ Right panel shows Mem0 retrieval
   ↳ Output: Ritz, Savoy, Claridge's + starred restaurants

2. "What flights from JFK to LHR for July 15-19?"
   ↳ Watch: search_logistics() for flights
   ↳ Output: Business class options prioritized (per Samantha's preference)

3. "How about hotels near the British Museum?"
   ↳ Watch: search_logistics() for luxury hotels
   ↳ Output: 5-star properties only (agent knows Samantha won't accept 3-star)

4. "Generate itinerary and calendar."
   ↳ Watch: Agent combines flights + hotels + activities
   ↳ Output: Polished itinerary with exact times
```

**Time:** ~6 minutes
**Wow factor:** Agent knows Samantha's preferences without her stating them (Mem0 + Redis context)

---

### Persona 3: Alex_Budget_Backpacker (Cost-Conscious Alternative)
**Goal:** Show context-aware personalization with different constraints

**Pre-loaded preferences:**
- Budget backpacker, Austin TX
- Priorities: hostels, street food, free activities, cheap flights
- Uses budget airlines and travel hacking

```
1. "I want to backpack Southeast Asia in December. What's cheapest?"
   ↳ Watch: Agent searches for budget destinations
   ↳ Right panel shows search_general() for cheap regions
   ↳ Output: Thailand/Vietnam recommended (Dec is shoulder season, cheap flights)

2. "Can you find cheap flights from Austin to Bangkok Dec 1-15?"
   ↳ Watch: search_logistics() for budget airlines
   ↳ Output: Southwest/Spirit + Asian budget carriers
   ↳ Agent prioritizes lowest price (Alex's #1 value)

3. "What hostels and cheap eats in Chiang Mai?"
   ↳ Watch: search_general() for hostels + street food
   ↳ Output: Old City recommendations, night bazaar food stalls

4. "Give me the calendar for my flight dates."
   ↳ Output: Simple .ics with travel dates
```

**Time:** ~4 minutes
**Wow factor:** Same agent, completely different personalization (luxury → budget)

---

## Interview Talking Points

### "How does the agent remember preferences?"
→ **Mem0 + Redis dual-layer memory**
- Short-term (chat): Redis stores last 6-20 messages
- Long-term (facts): Mem0 stores "Shreya is vegetarian" or "Alex loves hostels"
- When seeding: insights from seed.json loaded into Mem0 at startup

### "Can it search real-time for flights?"
→ **Yes, Tavily + Scoped Search**
- `search_logistics()` restricted to Expedia, Kayak, Booking.com
- Returns live pricing, availability, and URLs
- Extracts top results for rich context

### "How is this better than ChatGPT travel planning?"
→ **Personalization + Tool Use**
- ChatGPT: Generic advice, hallucinates pricing
- This agent: Remembers your preferences, searches live data, generates calendar
- Each user gets own memory context (Shreya ≠ Mark)

### "Why Redis + Mem0?"
→ **Cost + Relevance**
- Redis: Cheap, fast chat history
- Mem0: Semantic search (embeddings) for "related memories" vs raw history
- Example: Agent can say "I remember you're vegetarian" even if you didn't say it this session

### "What about privacy?"
→ **Per-user isolation**
- Each user's chat is separate Redis key
- Each user's Mem0 memories are separate thread_id
- Clear Chat wipes only that user's history

---

## Customization Examples

### Change the model (cost optimization)
```bash
# In .env, change from gpt-4o-mini to something cheaper:
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Already cheap (~$0.03 per 1K input tokens)

# For Mem0 embeddings (always text-embedding-3-small):
MEM0_EMBEDDING_MODEL=text-embedding-3-small  # ~$0.02 per 1M tokens
```

### Add a new seeded user
Edit `context/seed.json`:
```json
{
  "user_memories": {
    "NewUserName": [
      {
        "insight": "NewUserName is a software engineer who loves hiking."
      },
      {
        "insight": "NewUserName lives in Denver and has a flexible budget."
      }
    ]
  }
}
```

Restart the app and you'll see a new tab.

### Modify search results count
```bash
# In .env:
MAX_SEARCH_RESULTS=5   # Default: 5 results per search
```

---

## Common Issues & Fixes

### "Chat not persisting between messages"
```bash
# Check Redis is running:
docker ps | grep redis

# Check REDIS_URL in .env:
grep REDIS_URL .env
# Should be: redis://localhost:6379
```

### "Preferences not remembered"
```bash
# Check Mem0 is initializing:
# Look for "🧠 Creating Mem0 provider for user: [USERNAME]" in logs

# Restart the app and try again:
uv run gradio_app.py
```

### "Search results are stale / hallucinated"
```bash
# This is Tavily, not the agent
# Tavily is a real web search, so results are live
# If dates/prices seem off, Tavily's index might lag real-time booking sites
```

### "API rate limit"
```bash
# Reduce search frequency or increase costs:
# Option 1: Fewer searches (ask agent to "be concise")
# Option 2: Use gpt-4o-mini (cheaper) instead of gpt-4
```

---

## Stopping the App

```bash
# In the terminal running uv run gradio_app.py:
# Press Ctrl+C

# To stop Redis:
docker stop redis-travel
docker rm redis-travel

# To keep Redis running for next session:
# Leave it as is (docker automatically restarts if your machine reboots)
```

---

## Success Criteria for Demo

- [ ] App launches at localhost:7860
- [ ] Can switch between Mark, Shreya, Alex, Samantha user tabs
- [ ] Tool logs visible in right panel
- [ ] search_logistics() returns flight/hotel results
- [ ] search_general() returns activities/attractions
- [ ] Preferences remembered across messages (Mem0)
- [ ] Calendar export works (.ics file created)
- [ ] "Clear Chat" button wipes history for current user

---

## For Your Interview

**Key story:** "This isn't just a chatbot—it's a personalized agent that remembers your preferences, searches real-time data (flights, hotels, activities), and exports itineraries to your calendar. Each user gets isolated memory, so your travel style (budget vs luxury) is captured and reused."

**Time budget:** 20 minutes end-to-end (5 min setup + 15 min demo)

**Backup plan:** If Redis doesn't start, use **Mem0 Cloud** mode instead:
```bash
# In .env:
MEM0_CLOUD=true
MEM0_API_KEY=your-mem0-cloud-key
# No Redis needed (Mem0 Cloud handles vector store)
```

---

Go crush this demo! 🚀

