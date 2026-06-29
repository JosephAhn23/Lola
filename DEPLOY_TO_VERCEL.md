# 🚀 Deploy Vagabond AI to Vercel

## Option 1: Frontend on Vercel + Backend on Fly.io (RECOMMENDED)

This is the easiest and most scalable approach.

### Step 1: Deploy Frontend to Vercel

#### 1a. Create Vercel Account
- Go to https://vercel.com
- Sign up with GitHub
- Create a new project

#### 1b. Deploy Frontend
```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"

# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

Follow the prompts:
- Link to GitHub repo: Yes
- Copy settings: Yes
- Deploy: Yes

**Your frontend is now live!** 🎉

#### 1c. Set Environment Variable
In Vercel Dashboard:
1. Go to Settings → Environment Variables
2. Add: `VITE_API_URL` = `https://YOUR-BACKEND-URL.fly.dev`
3. Redeploy

### Step 2: Deploy Backend to Fly.io

#### 2a. Install Fly CLI
```bash
# Mac
brew install flyctl

# Verify
flyctl version
```

#### 2b. Create Fly App
```bash
cd /Users/josephahn/Downloads/lola

# Login to Fly
flyctl auth login

# Launch app
flyctl launch

# Follow prompts:
# - App name: vagabond-ai-backend
# - Region: sjc (or closest to you)
# - Create database: No
# - Dockerfile: No
```

#### 2c. Create Dockerfile
```bash
cat > Dockerfile << 'EOF'
FROM python:3.13-slim

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY pyproject.toml uv.lock ./

# Install Python deps
RUN pip install --no-cache-dir uv && \
    uv sync --no-dev

# Copy app
COPY . .

# Expose port
EXPOSE 8000

# Run
CMD ["uvicorn", "backend_api:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
```

#### 2d. Deploy Backend
```bash
flyctl deploy
```

Wait for deployment to complete. You'll get a URL like:
```
https://vagabond-ai-backend.fly.dev
```

#### 2e. Update Frontend
In Vercel Dashboard:
- Environment Variables
- Set `VITE_API_URL` = `https://vagabond-ai-backend.fly.dev`
- Redeploy (or it auto-redeploys)

### ✅ Done!

Your app is now live:
- **Frontend:** https://YOUR-PROJECT.vercel.app
- **Backend:** https://vagabond-ai-backend.fly.dev

---

## Option 2: Simpler - Frontend Only (Demo Version)

If you just want a demo without backend functionality:

```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
vercel
```

The frontend will deploy with mock data (no live chat).

---

## Option 3: Localhost + Frontend on Vercel

For development/testing:

```bash
# Terminal 1: Start backend locally
cd /Users/josephahn/Downloads/lola
uvicorn backend_api:app --port 8000

# Terminal 2: Deploy frontend
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
vercel dev
```

Frontend will call `localhost:8000` for API.

---

## 📋 Environment Variables for Vercel

**Vercel Dashboard → Settings → Environment Variables**

| Name | Value | Notes |
|------|-------|-------|
| `VITE_API_URL` | `https://vagabond-ai-backend.fly.dev` | Or your backend URL |

---

## 🆘 Troubleshooting

### Frontend deploys but shows blank page
- Check build logs in Vercel
- Ensure `npm run build` works locally
- Verify Node version is 18+

### Backend deployment fails
- Check `Dockerfile` is in repo root
- Ensure `backend_api.py` exists
- Check `pyproject.toml` has all deps
- View logs: `flyctl logs`

### Frontend can't reach backend
- Check CORS is enabled in `backend_api.py` (it is by default)
- Verify `VITE_API_URL` in Vercel env vars
- Check backend is actually running: `curl https://YOUR-BACKEND/health`

### "Cannot find module" error
- Ensure `npm install` ran successfully
- Delete `node_modules` and `package-lock.json`, run `npm install` again

---

## 📝 Quick Summary

### Best Setup (Option 1):

1. **Frontend:** `vercel` → Deploy to Vercel
2. **Backend:** `flyctl launch` + `flyctl deploy` → Deploy to Fly.io
3. **Connect:** Set `VITE_API_URL` env var in Vercel
4. **Done:** Both live and talking to each other ✅

### Cost:
- Vercel: Free tier (100GB/month bandwidth)
- Fly.io: Free tier (3 shared-cpu VMs, 3GB storage)
- **Total:** $0

---

## 🔗 Useful Links

- Vercel: https://vercel.com/docs
- Fly.io: https://fly.io/docs/
- Environment Variables: https://vercel.com/docs/projects/environment-variables

---

## ✨ Now Your App is Live!

Share this link with anyone:
```
https://YOUR-VERCEL-URL.vercel.app
```

They can use Vagabond AI from anywhere! 🌍
