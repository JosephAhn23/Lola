# 🚀 START VAGABOND AI - STEP BY STEP

## You need 3 terminals running. Follow EXACTLY:

---

## **TERMINAL 1: Redis**
```bash
docker start redis-travel
```

Wait for it to say: `redis-travel`

Then verify:
```bash
docker ps | grep redis
```

Should show redis-travel running.

---

## **TERMINAL 2: Ollama LLM**
```bash
ollama
```

Wait for it to show:
```
pulling model...
LLaMA is running on 0.0.0.0:11434
```

Leave this running.

---

## **TERMINAL 3: Python Backend API**
```bash
cd /Users/josephahn/Downloads/lola
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
uvicorn backend_api:app --reload --port 8000
```

Wait for:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

Leave this running.

---

## **TERMINAL 4: React Frontend**
```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
npm run dev
```

Wait for:
```
  ➜  local:   http://localhost:5173/
  ➜  press h to show help
```

---

## **THEN: Open Browser**

Go to:
```
http://localhost:5173
```

You should see the Vagabond AI app.

---

## ✅ Verify All 4 Services Running

In a NEW terminal, run:
```bash
echo "Checking services..."
docker ps | grep redis && echo "✅ Redis running" || echo "❌ Redis NOT running"
lsof -i :11434 | grep -q LISTEN && echo "✅ Ollama running" || echo "❌ Ollama NOT running"
lsof -i :8000 | grep -q LISTEN && echo "✅ Backend running" || echo "❌ Backend NOT running"
lsof -i :5173 | grep -q LISTEN && echo "✅ Frontend running" || echo "❌ Frontend NOT running"
```

Should see all 4 ✅ marks.

---

## 🎯 If Something Fails

### Redis error?
```bash
docker ps -a | grep redis-travel
# If it exists but stopped:
docker start redis-travel

# If it doesn't exist:
docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
```

### Ollama error?
```bash
# Make sure Ollama is installed
which ollama

# Start it:
ollama
```

### Backend won't start?
```bash
cd /Users/josephahn/Downloads/lola
python3 -c "from backend_api import app; print('✅ Backend OK')"
```

### Frontend won't start?
```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
npm install
npm run dev
```

### Can't connect to localhost:5173?
```bash
# Make sure frontend terminal shows this:
# ➜  local:   http://localhost:5173/

# Check all services are running:
lsof -i :5173
```

---

## 🎬 Test It Works

1. Open http://localhost:5173
2. Type in chat: `"Plan a trip to Paris"`
3. Should see response appear in 2-5 seconds
4. Should see logs in the right sidebar

If you see a response, **YOU'RE DONE!** Everything works! 🎉

---

## 📋 Checklist

- [ ] Terminal 1: Redis running (`docker start redis-travel`)
- [ ] Terminal 2: Ollama running (`ollama`)
- [ ] Terminal 3: Backend running (`uvicorn backend_api:app --reload --port 8000`)
- [ ] Terminal 4: Frontend running (`npm run dev`)
- [ ] Browser: http://localhost:5173 loads
- [ ] Chat: Type message and get response

---

## 🆘 Still Having Issues?

1. **Check all 4 terminals are still running** (didn't close by accident)
2. **Check no other apps using those ports** (5173, 8000, 6379, 11434)
3. **Restart services in this order:**
   - Stop Frontend (Ctrl+C)
   - Stop Backend (Ctrl+C)
   - Stop Ollama (Ctrl+C)
   - Restart all 3 in order

4. **Copy exact error message and check for typos**

---

**Most common issue:** Forgot to start one of the 4 services. Check all 4 terminals are running! ✅

