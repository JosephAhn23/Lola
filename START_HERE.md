# 🎯 START HERE - Your Demo is Ready!

## What You Have

Your AI Travel Concierge demo is fully configured with:

✅ **Repo cloned** — `/Users/josephahn/Downloads/lola`  
✅ **Dependencies installed** — via `uv sync --python 3.13`  
✅ **Four personas configured** — Mark, Alex, Samantha, Shreya  
✅ **Three tools ready** — search_logistics, search_general, generate_calendar_ics  
✅ **Complete documentation** — 4 guide files to read

---

## What You Need to Do (30 minutes)

### 1️⃣ Get Your API Keys (10 min)

**You need 3 keys:**

| Key | Where | Notes |
|-----|-------|-------|
| **OpenAI** | https://platform.openai.com/account/api-keys | Starts with `sk-` |
| **Tavily** | https://tavily.com | Free tier OK |
| **Azure OpenAI** | https://portal.azure.com | Deploy gpt-4o-mini |

👉 **Azure is required** — this repo uses Azure OpenAI. Free trial at https://azure.microsoft.com/free/

### 2️⃣ Update .env (5 min)

```bash
cd /Users/josephahn/Downloads/lola
nano .env  # or open in VS Code
```

Fill in your Azure OpenAI details:
```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key
TAVILY_API_KEY=your-tavily-key
TRAVEL_AGENT_MODEL=gpt-4o-mini  # Your Azure deployment name
```

### 3️⃣ Start Redis (2 min)

```bash
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

### 4️⃣ Launch App (2 min)

```bash
cd /Users/josephahn/Downloads/lola
source ~/.local/bin/env
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uv run gradio_app.py
```

Opens at: http://localhost:7860

### 5️⃣ Run Your Demo (20 min)

👉 Read: **DEMO_QUICK_REFERENCE.md** (has the full 20-min demo script)

---

## 📚 Documentation Guide

Read these in order:

### 1. **README_DEMO.md** ← Read this FIRST
Summary of everything + talking points. (5 min read)

### 2. **DEMO_QUICK_REFERENCE.md** ← Read this for your demo script
Exact queries to run for Mark, Samantha, and Alex personas. (3 min read)

### 3. **DEMO_SETUP.md** ← Read if you need detailed explanations
Full setup guide with Azure OpenAI instructions. (10 min read)

### 4. **SETUP_CHECKLIST.md** ← Read for troubleshooting
Pre-demo checklist and common issues. (5 min read)

---

## 🎯 Your Demo in 3 Scenarios (20 minutes)

### Scenario 1: Mark (Cold Start)
- User has no prior preferences
- Agent asks clarifying questions
- Shows context building across messages
- **Time: 8 min**

### Scenario 2: Samantha (Luxury Traveler)
- Pre-loaded preferences (Marriott Platinum, United 1K, Amex Centurion)
- Agent instantly personalizes (Mem0 memory)
- Shows business class flights + 5-star hotels
- **Time: 6 min**

### Scenario 3: Alex (Budget Backpacker)
- Pre-loaded preferences (hostels, cheap flights, street food)
- Agent personalizes completely differently
- Shows budget airlines + cheap destinations
- **Time: 4 min**

**Total: 18 min + Q&A**

---

## 🧠 Why This Demo Impresses

1. **Per-user memory** — Same agent, completely different personalization for each user
2. **Real-time search** — Actually finds flights/hotels (not hallucinated)
3. **Actionable output** — Exports to calendar (.ics format)
4. **Advanced architecture** — Mem0 + Redis + Tavily + Agent Framework

---

## ⏱️ Timeline

- **Now:** Read README_DEMO.md (5 min)
- **Today:** Get API keys, update .env (15 min)
- **Tomorrow:** Start Redis → Launch app → Test (5 min)
- **Demo day:** Run DEMO_QUICK_REFERENCE.md script (20 min)

**Total time commitment: ~45 minutes**

---

## 🚀 Right Now

1. Open **README_DEMO.md** (in this directory)
2. Follow the setup steps
3. Come back to DEMO_QUICK_REFERENCE.md when you're ready to demo

---

## ❓ Quick Answers

**Q: Do I need Azure?**  
A: Yes, this repo uses Azure OpenAI. Free trial at https://azure.microsoft.com/free/

**Q: Can I use standard OpenAI instead?**  
A: The repo is designed for Azure, but you can modify agent.py to use standard OpenAI (more work).

**Q: What if Redis doesn't work?**  
A: Use Mem0 Cloud instead (set `MEM0_CLOUD=true` in .env).

**Q: How much does this cost to demo?**  
A: Minimal. gpt-4o-mini is ~$0.03 per 1K tokens. One demo ≈ $0.50.

**Q: Can I reuse the personas?**  
A: Yes! They're in `context/seed.json`. Edit to add your own.

---

## 📞 Support

If something breaks:
1. Check **SETUP_CHECKLIST.md** (troubleshooting section)
2. Verify Redis is running: `docker ps | grep redis-travel`
3. Check .env has all 4 Azure keys
4. Read the error message carefully (it usually tells you what's wrong)

---

## ✨ You're Ready!

Everything is set up. Your demo is impressive because it shows:

✅ Advanced AI architecture (Mem0 + Agent Framework)  
✅ Real-time tool use (Tavily search)  
✅ Per-user personalization (memory isolation)  
✅ Production-ready implementation (Redis, Docker, API integration)

**This is the kind of project that impresses technical interviewers.**

---

## Next: Read README_DEMO.md

👉 **[Open README_DEMO.md](README_DEMO.md)**

Then come back to this file when you're ready to demo.

Good luck! 🚀

