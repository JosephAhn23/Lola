# 🎤 AI Travel Concierge - Voice-Enabled Demo Script

**Duration:** 20 minutes  
**Format:** Live interaction demo with 3 personas  
**Goal:** Show personalized AI, memory, real-time search, and voice I/O

---

## Pre-Demo Setup (5 minutes)

### Before you start:
- [ ] Redis running: `docker run --name redis-travel -p 6379:6379 -d redis:8.0.3`
- [ ] .env file filled with API keys
- [ ] App launched: `uv run gradio_app_voice.py`
- [ ] Browser open to `http://localhost:7860`
- [ ] Speaker volume turned up
- [ ] Microphone tested and working

### What to tell the interviewer:

> "I built a voice-enabled AI travel concierge that combines three powerful technologies: OpenAI's Whisper for speech-to-text, pyttsx3 for offline text-to-speech, and an advanced memory system using Redis + Mem0. Each user's preferences are remembered, so the agent personalizes differently based on their travel style—whether they're a budget backpacker or a luxury executive."

---

## Scenario 1: Cold Start User (Mark) — 6 minutes

**Goal:** Demonstrate the agent learning preferences and asking clarifying questions.

**Pre-demo note:** Mark has NO seeded preferences, so every interaction builds context.

### Step 1: Voice Introduction (1 min)

**Action:** Click the 🎤 microphone button and speak:

```
"I'm interested in winter travel. I like places where you can see snow."
```

**What the agent should do:**
- Transcribe your voice to text (shown in "Transcription Status")
- Respond naturally, acknowledging your preference
- Suggest clarifying questions

**Expected response (paraphrased):**
> "That sounds wonderful! Winter travel to snowy destinations can be magical. To help you find the perfect trip, I'd love to know a bit more. Are you thinking alpine mountain destinations like the Swiss Alps or Japanese ski resorts? Or perhaps charming winter village experiences? Also, do you have flexible dates, or are you looking at a specific time frame?"

**Agent reasoning shown:** Chain-of-thought (if "Show Agent Reasoning" is enabled)
- Agent recalls: "User = winter travel + snow preference"
- Agent decides: "Need to narrow down destination type"
- Agent action: "Ask clarifying question"

### Step 2: Text Follow-up (1 min)

**Action:** Type or speak:

```
"I really love Nordic countries. What about visiting Norway in December?"
```

**Expected response (paraphrased):**
> "Norway in December is absolutely stunning! Fresh snow, Northern lights if you're lucky, and cozy cabin vibes. Let me search for some great options. Are you interested in exploring cities like Oslo or Bergen, or would you prefer mountain towns and ski resorts? Also, what's your approximate budget—are you looking for luxury lodges, mid-range hotels, or budget-friendly options?"

**Agent action:** The agent has now captured:
- ✅ Preference: Winter, Nordic countries
- ✅ Destination: Norway, December
- ❓ Question: Budget/accommodation preference

### Step 3: Search Integration (2 min)

**Action:** Say or type:

```
"I'd like a 5-day itinerary for Oslo and Lillehammer in mid-December. I prefer mid-range accommodations and want to do some skiing."
```

**What happens:**
- ✅ Tool called: `search_logistics()` for flights + hotels
- ✅ Tool called: `search_general()` for activities (skiing, sightseeing)
- **Right panel shows:** 
  - 🔧 search_logistics: "flights to Oslo, mid-December"
  - 🔧 search_general: "things to do in Lillehammer ski resort"

**Expected response (paraphrased):**
> "Perfect! Here's a 5-day itinerary:
>
> **Day 1 (Dec 13):** Arrive Oslo  
> - Overnight: Radisson Blu (mid-range, $120/night)  
> - Evening: Explore Karl Johans Gate
>
> **Day 2-3 (Dec 14-15):** Lillehammer (Ski Days)
> - Hotel: Lillehammer Resort & Spa ($130/night)
> - Skiing at Hafjell and Lillehammer Alpine Centers
>
> **Day 4 (Dec 16):** Oslo Christmas Markets
> - Stortorget Christmas Market, ice skating at Spikersuppa
>
> **Day 5 (Dec 17):** Depart
>
> **Flights:** Norwegian Air LHR → OSL Dec 13, $180 round-trip
> 
> Would you like me to generate a calendar for this itinerary?"

### Step 4: Calendar Export (1 min)

**Action:** Say or type:

```
"Yes, give me the calendar please."
```

**What happens:**
- ✅ Tool called: `generate_calendar_ics()`
- **Right panel shows:** 
  - 📅 Calendar file created: `/assets/calendars/Mark/norway-dec-itinerary.ics`
- **Voice output plays:** Agent summarizes the itinerary aloud

**Expected response:**
> "[Spoken] Calendar ready! You can import this into Apple Calendar, Google Calendar, or Outlook. Enjoy your Norwegian winter adventure!"

**Demo interaction point:** 
> "As you can see, Mark started with just a preference for 'snowy winter travel' and through conversation, we narrowed it down to a complete 5-day Norway itinerary with flights and hotels. The agent asked the right questions, did real-time searches, and generated a calendar file."

---

## Scenario 2: Seeded User (Samantha_Luxury_Traveler) — 6 minutes

**Goal:** Demonstrate Mem0 long-term memory personalization.

**Pre-demo note:** Samantha has pre-seeded preferences that the agent knows from startup.

### Seeded Preferences (in context/seed.json):
```
Samantha:
- "45-year-old C-suite executive"
- "Marriott Platinum Elite, United Airlines 1K, Amex Centurion holder"
- "Prefers business-class flights, 5-star hotels, Michelin-starred dining"
- "Based in NYC, frequently travels to London, Tokyo, Paris"
- "Wants tight, productive schedules"
```

### Step 1: Switch to Samantha (30 sec)

**Action:** Click the "Samantha_Luxury_Traveler" tab at the top.

**What happens:**
- Chat history clears (Samantha's previous conversations load)
- **Important:** The agent now has Samantha's memories loaded from Mem0

**You'll see:** Agent events show:
```
🧠 Mem0: Retrieved user preferences for Samantha
✅ Long-term memory loaded: 5 insights
```

### Step 2: Luxury Business Trip Request (2 min)

**Action:** Speak or type:

```
"I have a 4-day business trip to London next month, February 10-14. I need something sophisticated with excellent business amenities and Michelin-starred dining."
```

**What the agent does:**
- ✅ Recognizes Samantha's profile (Amex Centurion = luxury access)
- ✅ Recalls: "Samantha uses United Airlines 1K"
- ✅ Recalls: "Samantha stays at Marriott properties (Platinum Elite)"
- ✅ Recalls: "Samantha wants Michelin-starred restaurants"

**Expected response (paraphrased):**
> "Excellent, Samantha. I know you prefer the finest experiences. For your London trip, I'm searching for:
>
> **Accommodation:** Marriott Collection luxury properties in Mayfair or Knightsbridge
> - The Savoy (historic luxury, $450+/night, Michelin restaurant on-site)
> - Four Seasons Park Lane ($500+/night, Park Restaurant - Michelin dining)
> - Claridge's ($400+/night, iconic luxury, Michelin-starred Fera)
>
> **Flights:** United business class from JFK → LHR (you maintain 1K status perks)
> - Outbound: UA104 JFK 7:00pm → LHR 6:55am+1 (flatbed seat)
> - Return: UA101 LHR 7:00pm → JFK 9:55pm (flatbed seat)
>
> **Dining reservations:** Booking Michelin-starred restaurants
> - Day 1: Dinner at Petrus (3 Michelin stars) - £195pp
> - Day 2: Lunch at Pollen Street Social (2 stars) - £85pp
> - Day 3: Dinner at Alain Ducasse (3 Michelin stars) - £215pp
>
> Would you like hotel confirmations or restaurant reservations?"

**Demo talking point:**
> "Notice the agent didn't have to ask about Samantha's preferences. It remembered: 'She uses United, stays at Marriott Platinum properties, and loves Michelin dining.' This is Mem0—long-term memory that persists across sessions."

### Step 3: Chain-of-Thought Transparency (2 min)

**Action:** Enable the "💭 Show Agent Reasoning" checkbox if it's not already on.

**Action:** Ask or type:

```
"Why did you recommend those specific restaurants?"
```

**What the agent shows (with reasoning enabled):**
```
💭 Agent Reasoning:

1. User Context: Samantha = C-suite, luxury preferences, Michelin enthusiast
2. Available Data: 3-Michelin star restaurants in London (Petrus, Alain Ducasse)
3. Strategy: Match restaurant tier to user's profile (highest quality)
4. Confirmation: Previous memories show Samantha dines at 3-star venues
5. Decision: Recommend only 3-star or top 2-star restaurants for consistency
6. Output: Personalized restaurant list with price and Michelin ratings
```

**Expected response (paraphrased, with reasoning shown):**
> "**My reasoning:** You're a Michelin-level diner based on your history. London's 3-star restaurants are Petrus and Alain Ducasse—both absolutely world-class. I added one 2-star (Pollen Street Social) for variety and lunch flexibility. Each offers a different cuisine style to give you variety across your 4-day stay. Would you like me to check availability and make reservations?"

**Demo talking point:**
> "The 'Show Agent Reasoning' feature demonstrates transparency. You can see how the agent is thinking: it's using long-term memory (Samantha's preferences), applying business logic (matching restaurant tier to profile), and making intentional recommendations. This builds trust."

### Step 4: Instant Calendar (1 min)

**Action:** Say or type:

```
"Generate my London calendar, please."
```

**What happens:**
- ✅ Tool: `generate_calendar_ics()` creates a 4-day London itinerary
- **Voice output plays:** Agent confirms the calendar
- Calendar shows flights, hotel, restaurants, business meetings

**Expected response:**
> "[Spoken] London itinerary ready! Business-class flights, Savoy reservation February 10-14, and Michelin reservations confirmed. Check your calendar app."

**Demo talking point:**
> "From start to finish, this was a 2-minute conversation. The agent:
> 1. Recognized Samantha's profile (Mem0 memory)
> 2. Recommended appropriate luxury options
> 3. Showed its reasoning (chain-of-thought)
> 4. Generated an actionable calendar (one click into your calendar app)
> 
> All personalized to Samantha's preferences."

---

## Scenario 3: Budget Backpacker (Alex_Budget_Backpacker) — 4 minutes

**Goal:** Demonstrate context-aware personalization with a completely different traveler profile.

**Pre-demo note:** Alex has completely opposite preferences from Samantha.

### Seeded Preferences:
```
Alex:
- "25-year-old budget backpacker"
- "Prefers hostels, street food, free activities"
- "Uses budget airlines (Southwest, Spirit)"
- "Interested in tech conferences and open-source communities"
- "Lives in Austin, Texas"
```

### Step 1: Switch to Alex (30 sec)

**Action:** Click the "Alex_Budget_Backpacker" tab.

**What happens:**
- Chat history clears
- Mem0 loads Alex's budget preferences

### Step 2: Budget Travel Query (2 min)

**Action:** Speak or type:

```
"I want to backpack Southeast Asia for 2 weeks in December. What's the cheapest way to travel from Austin?"
```

**What the agent does:**
- ✅ Recalls: Alex = budget, hostels, cheap flights
- ✅ Recalls: Alex interested in tech communities
- ✅ Strategy: Recommend shoulder-season destinations, budget airlines, hostels

**Expected response (paraphrased):**
> "December is perfect for Southeast Asia backpacking—shoulder season in Thailand/Vietnam means lower prices and fewer tourists. Here's my plan:
>
> **Flights:** Austin → Bangkok (roundtrip, 14 days)
> - Southwest: AUS → LAX ($89), LAX → BKK ($280, 3rd-party airline) = ~$369 total
> - Alternative: Spirit Air ($89 each leg, $268 total if willing to tolerate budget experience)
> 
> **Budget Breakdown (per day):**
> - Hostel: $8-12/night (Bangkok $10, Chiang Mai $8, Phuket $12)
> - Street food meals: $2-4/day
> - Activities: $0-5/day (temples, hiking, markets are free)
> - Total daily budget: $12-21
>
> **14-day itinerary:**
> - Days 1-3: Bangkok (Khao San Road, temples, night markets)
> - Days 4-7: Chiang Mai (Open-source meetups at Punspace coworking, elephant sanctuary day trip)
> - Days 8-10: Koh Samui (beaches, snorkeling, hostel beach parties)
> - Days 11-14: Phuket (Karon Beach hostel scene, Patong nightlife)
>
> **Tech bonus:** There's a Thailand Devs meetup in Bangkok Dec 15-17 if you want to network with open-source developers!
>
> Total estimated cost: flights + 14 days = ~$600-700. Would you like hostel recommendations?"

**Agent reasoning (if shown):**
```
💭 Agent Reasoning:

1. User Context: Alex = budget backpacker, tech interests, Austin-based
2. Season Strategy: December = shoulder season in Thailand/Vietnam (cheap)
3. Budget Optimization: Spirit/Southwest for flights, hostels for lodging
4. Tech Angle: Found local tech meetups in Bangkok (matches interests)
5. Timeline: 2 weeks supports 3-4 destinations (not rushed, good pace)
6. Recommendation: Southeast Asia is the cheapest region for backpacking
7. Output: Detailed budget breakdown with hostel suggestions
```

**Demo talking point:**
> "Notice the difference? With Samantha, we recommended $500/night hotels and Michelin dining. With Alex, we're recommending $10 hostels and street food. Same agent, same tools, completely different personalization. This is what Mem0 + context awareness means."

### Step 3: Quick Calendar (1 min)

**Action:** Say:

```
"Generate the itinerary calendar."
```

**What happens:**
- ✅ Calendar created with flights, hostel stay dates, free activities
- **Voice output:** Agent confirms the 2-week Southeast Asia adventure

**Expected response:**
> "[Spoken] Southeast Asia adventure locked in! 14 days, $600-700 total, starting December 10th from Austin. Have an amazing backpacking trip!"

---

## Wrap-Up: Interview Talking Points (2-3 min)

### Key Points to Emphasize:

1. **Personalization at Scale**
   - Same agent, three completely different recommendations
   - Memory is per-user, so preferences are isolated and respected

2. **Dual-Layer Memory**
   - Short-term: Redis chat history (within-session context)
   - Long-term: Mem0 + embeddings (remember facts across sessions)
   - Together: agent knows both "what we discussed today" and "who you are"

3. **Real-Time Accuracy**
   - Tools call live search (Tavily API)
   - Flights, hotels, prices are current—not hallucinated
   - Users can trust the information

4. **Trust Through Transparency**
   - "Show Reasoning" button reveals chain-of-thought
   - Users see *why* the agent made recommendations
   - Especially important for high-stakes decisions (flights, hotels)

5. **Voice as the Interface**
   - Whisper transcription: accurate, offline, free
   - pyttsx3 TTS: offline, no API keys, low latency
   - "Just ask" interface—conversational, natural

6. **Calendar Integration**
   - Final output is actionable (.ics calendar file)
   - One-click import into any calendar app
   - No friction between planning and execution

---

## Potential Q&A

**Q: "How does it handle mistakes or hallucinations?"**

**A:** 
> "The agent uses real-time search tools. If I say 'show me flights to London,' it queries Tavily (which searches Expedia, Kayak, etc.), not making up prices. The only hallucination risk is in the agent's prose—the data is always fresh.
> 
> For trust, I added the 'Show Reasoning' toggle so users can see the agent's logic before acting. If the reasoning looks off, they can correct it."

**Q: "How scalable is the memory system?"**

**A:**
> "Each user gets their own Redis key for chat history and their own Mem0 thread_id for long-term memories. Memory is isolated—Samantha's preferences don't leak to Alex.
> 
> For scale: Redis handles millions of chat histories, and Mem0's vector search is efficient for thousands of facts per user. Production would use Azure Managed Redis (handles 1000s of concurrent users)."

**Q: "What's the cost?"**

**A:**
> "For a 20-minute demo:
> - OpenAI (gpt-4o-mini for agent): ~$0.02
> - Tavily search: ~$0.10 (heavy tool use)
> - Text-to-speech: Free (pyttsx3 is local)
> - Speech-to-text: Free (Whisper runs locally)
> - Total demo cost: ~$0.15
>
> At scale, with many users, the per-interaction cost is sub-$0.50 while delivering high-value personalization."

**Q: "How do you prevent memory poisoning (bad data being stored)?"**

**A:**
> "Mem0 insights are extracted from conversations—there's no direct data injection. If a user says something wrong (e.g., 'I live on Mars'), it gets stored but won't cause problems because:
> 1. It's tagged as a user memory (flagged for potential verification)
> 2. The agent learns to deprioritize contradictory facts
> 3. Users can always clear chat history with 'Clear Chat'
>
> For production, I'd add a memory review dashboard where users approve/edit stored facts."

**Q: "Why Mem0 + Redis instead of just using vector search?"**

**A:**
> "Both are needed:
> - **Redis chat history:** Fast, cheap, perfect for 'remember what we discussed 5 messages ago'
> - **Mem0 vector search:** Semantic matching for 'based on everything I know about you, here's what I'll recommend'
>
> Chat history alone = repetitive. Vector search alone = missing recent context. Together, they give the agent full context awareness."

---

## Demo Troubleshooting

| Issue | Fix |
|-------|-----|
| **Microphone not recording** | Check browser permissions, try `chrome://settings/privacy/microphone` |
| **Transcription says "[No audio provided]"** | Ensure microphone has input level, click mic icon again |
| **Voice output doesn't play** | Check speaker volume, look for audio file in response area |
| **Agent responds slowly** | Normal—first API call initializes models. Subsequent turns are faster. |
| **Mem0 showing "error"** | Verify Redis is running: `docker ps \| grep redis-travel` |
| **Calendar file not generated** | Check if `assets/calendars/[USER]/` directory exists; create if needed |

---

## Success Criteria

By the end of the demo, your interviewer should see:

✅ Natural conversation with AI (not scripted Q&A)  
✅ Personalization driven by memory (same agent, different outputs)  
✅ Real-time accuracy (actual flights/hotels, not made-up)  
✅ Multi-modal interface (voice in, voice out, calendar output)  
✅ Transparency (chain-of-thought reasoning)  
✅ Production-grade architecture (Redis, Mem0, real APIs)  

---

## Post-Demo Discussion

**"What impressed you most?"**

**Suggested response:**
> "The personalization. Every travel agent will say 'I personalize recommendations,' but this actually does it. The agent remembers Samantha is a Marriott Platinum member and auto-recommends luxury properties. Alex gets budget hostels. Mark gets clarifying questions because we haven't locked in preferences yet.
> 
> That's because of two technologies working together:
> 1. **Mem0:** semantic memory, remembers facts about you
> 2. **Redis:** chat history, remembers context from this conversation
> 
> Most AI apps forget between sessions. This one doesn't."

**"What would you build next?"**

> "Three things:
> 1. **Multi-turn booking:** 'Make the flight reservation' → agent books directly via Skyscanner API
> 2. **User reviews:** 'Tell me about hotels Samantha stayed at before' → track past bookings for consistency
> 3. **Dynamic pricing alerts:** 'Notify me when flights drop' → email notifications for watched routes
> 
> All enabled by the Mem0 + Redis foundation that's already in place."

---

Good luck with your demo! 🚀

