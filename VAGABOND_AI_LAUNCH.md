# 🌍 Vagabond AI - Complete Launch Guide

**Transform to Travel App + Python Backend Integration**

---

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Redis running: `docker start redis-travel`
- Ollama running: `ollama` (or your LLM endpoint on port 11434)
- Node.js & npm installed
- Python 3.13 + uv

### Terminal 1: Start Python Backend

```bash
cd /Users/josephahn/Downloads/lola
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

# Install FastAPI if needed
pip install fastapi uvicorn

# Start backend API
uvicorn backend_api:app --reload --port 8000
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
✅ Initialization complete
```

### Terminal 2: Start React Frontend

```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"

# Install dependencies (first time only)
npm install

# Start dev server
npm run dev
```

**Expected output:**
```
  ➜  local:   http://localhost:5173/
  ➜  press h to show help
```

### Terminal 3 (Optional): Watch Logs

```bash
# Check if services are running
lsof -i :8000   # Backend
lsof -i :5173   # Frontend
lsof -i :11434  # Ollama
lsof -i :6379   # Redis
```

---

## 🌐 Access the App

**Open your browser:**
```
http://localhost:5173
```

---

## 📋 What's Integrated

### Frontend (React)
- ✨ Beautiful "Vagabond AI" UI from Figma
- 💬 Chat interface with personas
- 📅 Itinerary panel (collapsible)
- ⚡ AI thought process sidebar
- 🎨 Responsive design with Tailwind CSS

### Backend (Python)
- 🤖 Agent Framework for LLM orchestration
- 🏨 Hotel search via Gondola MCP
- ✈️ Flight search via letsfg-mcp
- 🧠 Mem0 for user preferences & memory
- ⚡ Redis for chat history
- 📡 FastAPI REST endpoints

### Connection
- Frontend → Backend API calls at `http://localhost:8000`
- Real-time chat with streaming responses
- Hotel & flight search integration
- User preference persistence

---

## 🎯 Demo Workflow

### 1. Select a Persona
Click the persona dropdown (top-right) to switch between:
- **Alex** - Budget Backpacker 🎒
- **Mark** - Business Traveler 💼
- **Samantha** - Luxury Traveler ✨
- **Shreya** - Adventure Seeker 🧗

### 2. Send a Message
Type in the chat input:
```
Plan a weekend trip to Paris for 2 people from NYC
```

### 3. Watch the Magic
- Left sidebar: Chat between you and Vagabond AI
- Right sidebar: Itinerary with flights, hotels, activities
- Far-right sidebar: AI thought process (Mem0, Tavily, Redis logs)

### 4. System Remembers
Send another message:
```
Also recommend some good restaurants
```

The AI remembers your previous preferences and context.

---

## 🔌 API Endpoints

### Health & Info
- `GET /health` - Service status
- `GET /info` - Service details

### Chat
- `POST /chat` - Send message, get response
  ```json
  {
    "message": "Plan a trip...",
    "user_id": "Alex_Budget_Backpacker"
  }
  ```

### Hotels
- `POST /hotels/search` - Search hotels
- `GET /hotels/{hotel_id}` - Hotel details
- `POST /hotels/{hotel_id}/book` - Book hotel

### Flights
- `POST /flights/search` - Search flights
- `GET /flights/{flight_id}` - Flight details
- `POST /flights/{flight_id}/book` - Book flight

### Example: Search Hotels
```bash
curl -X POST http://localhost:8000/hotels/search \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Paris, France",
    "check_in": "2026-12-15",
    "check_out": "2026-12-20",
    "guests": 2
  }'
```

---

## 🛠️ Architecture

```
┌────────────────────────────────────┐
│  Browser (localhost:5173)           │
│  ┌──────────────────────────────┐  │
│  │  React App (Vagabond AI)     │  │
│  │  - Personas                   │  │
│  │  - Chat UI                    │  │
│  │  - Itinerary panel            │  │
│  │  - AI process sidebar         │  │
│  └──────────────────────────────┘  │
└────────────┬───────────────────────┘
             │ HTTP REST API
             ↓
┌────────────────────────────────────┐
│  FastAPI Backend (localhost:8000)   │
│  ┌──────────────────────────────┐  │
│  │  /chat endpoint              │  │
│  │  /hotels/* endpoints         │  │
│  │  /flights/* endpoints        │  │
│  └──────────────────────────────┘  │
│             ↓                       │
│  ┌──────────────────────────────┐  │
│  │  Python Agent (agent.py)     │  │
│  │  - LLM orchestration         │  │
│  │  - Tool calling              │  │
│  │  - Memory management         │  │
│  └──────────────────────────────┘  │
└────────────┬───────────────────────┘
             ↓
    ┌────────┴────────┬─────────────┐
    ↓                 ↓             ↓
┌─────────┐     ┌──────────┐  ┌────────┐
│ Ollama  │     │ Mem0     │  │ Redis  │
│ LLM     │     │ Memory   │  │ Cache  │
│ 11434   │     │ Vector   │  │ 6379   │
└─────────┘     └──────────┘  └────────┘
    ↓                 ↓             ↓
┌─────────┐     ┌──────────┐  ┌────────┐
│  MCP    │     │  Hotels  │  │Flights │
│Gondola  │     │  Search  │  │ Search │
└─────────┘     └──────────┘  └────────┘
```

---

## ⚡ Features Working End-to-End

✅ **Chat** - Type naturally, get AI responses  
✅ **Hotel Search** - Find hotels via Gondola MCP  
✅ **Flight Search** - Find flights via letsfg-mcp  
✅ **Memory** - Remembers user preferences (Mem0)  
✅ **History** - Chat history stored in Redis  
✅ **Personas** - Switch between different travel styles  
✅ **Itinerary** - See trip timeline  
✅ **Logs** - Watch AI thought process  

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Frontend won't connect to backend** | Check backend is running on port 8000 with `lsof -i :8000` |
| **"Cannot find module" in React** | Run `npm install` in the React folder |
| **Ollama not found** | Start Ollama: `ollama` (or check port 11434 is open) |
| **Redis error** | Restart: `docker restart redis-travel` |
| **Slow responses** | Check Ollama is running properly |
| **Chat messages show error** | Check backend logs for Python errors |

---

## 🎬 Interview Demo Script

**Duration: 15-20 minutes**

### Setup (1 min)
- Show all three terminals running
- Show browser with React app loaded

### Demo (14 min)
1. **Persona Selection (1 min)**
   - Click "Mark" persona
   - Show tags (Business, 4-Star Hotels, Efficiency)

2. **Chat Example (5 min)**
   - Type: "Plan a NYC to London business trip for 3 days"
   - Watch AI response appear in real-time
   - Show logs on the right (Mem0, Tavily, Redis)
   - Show itinerary panel updating

3. **Follow-up Query (2 min)**
   - Type: "Make sure all flights are direct"
   - AI remembers context from previous message
   - Shows preference persistence

4. **Switch Persona (1 min)**
   - Click "Samantha" (Luxury Traveler)
   - Ask same query
   - Show different recommendations (5-star vs budget)

5. **Architecture Walkthrough (3 min)**
   - Point to React frontend
   - Point to Python backend
   - Explain MCP integration
   - Show API calls in network tab (F12)

6. **Close (2 min)**
   - Show cost breakdown (0 APIs except Ollama local)
   - Mention integration points (booking, export, etc.)

---

## 📦 Files Modified/Created

```
/Users/josephahn/Downloads/lola/
├── backend_api.py              ← NEW: FastAPI backend
├── Transform to Travel App/
│   └── src/app/App.tsx         ← MODIFIED: Connect to backend API
├── mcp_integration.py          ← Already created
├── agent.py                    ← Already created
└── config.py                   ← Already exists
```

---

## 🚀 Next Steps

1. **Run both servers** (2 terminals)
2. **Open browser** to http://localhost:5173
3. **Try the demo** with any persona
4. **Customize** as needed for your interview

---

## 📞 Support

- **Backend logs:** Check Terminal 1 for Python/FastAPI errors
- **Frontend logs:** Press F12 in browser for JS console
- **Network calls:** F12 → Network tab to debug API calls

---

**Status:** ✅ Fully integrated and ready  
**Setup time:** 5 minutes  
**Demo time:** 15-20 minutes  
**Cost:** $0 (everything local)  

**Let's transform travel planning! 🌍✈️**
