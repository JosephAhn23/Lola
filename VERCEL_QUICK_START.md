# ⚡ Vercel Deployment - Quick Start

## 🚀 Deploy in 5 Minutes

### Step 1: Install Vercel CLI
```bash
npm i -g vercel
```

### Step 2: Deploy Frontend
```bash
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
vercel --prod
```

Follow prompts:
- Scope: Your account
- Project name: `vagabond-ai` (or your choice)
- Build command: `npm run build` (default)
- Output directory: `dist` (default)
- Deploy: `Y`

**✅ Frontend is now LIVE!**

You'll get a URL: `https://vagabond-ai.vercel.app`

---

### Step 3 (Optional): Deploy Backend

If you want backend to work:

#### Option A: Fly.io (Recommended)
```bash
# Install Fly CLI
brew install flyctl

# Go to backend directory
cd /Users/josephahn/Downloads/lola

# Login & deploy
flyctl auth login
flyctl launch
flyctl deploy

# Get your URL (looks like: https://vagabond-ai-backend.fly.dev)
# Copy this URL
```

#### Option B: Railway.app (Also free)
1. Go to https://railway.app
2. Create new project
3. Deploy from GitHub
4. Connect Python repo
5. Get URL

#### Option C: Heroku (With credit card)
Similar process to Railway

---

### Step 4: Connect Frontend to Backend

**In Vercel Dashboard:**

1. Go to `https://vercel.com/dashboard`
2. Select your `vagabond-ai` project
3. Settings → Environment Variables
4. Add new:
   - Name: `VITE_API_URL`
   - Value: `https://your-backend.fly.dev` (or Railway/Heroku URL)
5. Save
6. Redeploy project (button in Deployments)

**✅ Frontend and Backend now talking!**

---

## 📋 Deployment Checklist

- [ ] Vercel CLI installed (`vercel --version`)
- [ ] Frontend built (`npm run build` creates `dist/` folder)
- [ ] Frontend deployed (`vercel --prod`)
- [ ] Frontend URL works (visit the URL)
- [ ] Backend deployed (Fly.io or Railway)
- [ ] Backend URL works (`curl https://backend-url/health`)
- [ ] Environment variable set in Vercel
- [ ] Vercel redeployed after env var change

---

## 🎯 Your App is Now Live!

Share this URL:
```
https://vagabond-ai.vercel.app
```

Anyone can use it! 🌍

---

## 💡 For Local Development

To test before deploying:

```bash
# Terminal 1: Backend
cd /Users/josephahn/Downloads/lola
uvicorn backend_api:app --reload --port 8000

# Terminal 2: Frontend dev server
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
npm run dev
```

Visit: `http://localhost:5173`

---

## ✅ Cost

- **Vercel:** Free (100GB bandwidth/month)
- **Fly.io:** Free (3 shared-cpu VMs)
- **Total:** $0

---

## 🆘 If Something Goes Wrong

### Frontend blank page
```bash
# Rebuild locally first
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"
npm run build

# Check dist folder exists
ls dist/
```

### Backend connection fails
```bash
# Test backend is running
curl https://your-backend-url/health

# Check VITE_API_URL in Vercel env vars
# (View in Vercel Dashboard)
```

### 404 on Vercel
- Wait 30 seconds after deploy
- Hard refresh browser (Ctrl+Shift+R)
- Check deployment logs in Vercel Dashboard

---

**You're done! Your app is live on Vercel! 🚀**
