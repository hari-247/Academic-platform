# ⚠️ IMPORTANT: Wrong Port!

## The Problem

You're trying to access: `http://localhost:8080/staff`

But the frontend should be on: `http://localhost:5173/staff`

## Why This Matters

- **Port 8000** = Backend API (FastAPI)
- **Port 5173** = Frontend (Vite/React) ← **This is what you need!**
- **Port 8080** = Something else (not your app)

## Quick Fix

### Step 1: Start the Frontend

Open a **new terminal** and run:

```bash
cd "bright-spark-route-main copy"
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

### Step 2: Open the Correct URL

Open your browser to:

```
http://localhost:5173/staff
```

**NOT** `http://localhost:8080/staff` ❌

## Complete Startup Guide

You need **2 terminals** running:

### Terminal 1: Backend (Already Running ✅)
```bash
# This is already working on port 8000
uvicorn app.main:app --reload --port 8000
```

### Terminal 2: Frontend (Need to Start)
```bash
cd "bright-spark-route-main copy"
npm run dev
```

## Then Access These URLs:

- **Frontend (Staff Portal)**: http://localhost:5173/staff
- **Frontend (Student Portal)**: http://localhost:5173/student
- **Backend API**: http://localhost:8000 (you don't access this directly in browser)

## Visual Guide

```
┌─────────────────────────────────────────┐
│  Browser                                │
│  http://localhost:5173/staff  ← USE THIS│
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  Frontend (Vite)                        │
│  Port 5173                              │
│  Serves React App                       │
└─────────────────┬───────────────────────┘
                  │ API Calls
                  ▼
┌─────────────────────────────────────────┐
│  Backend (FastAPI)                      │
│  Port 8000                              │
│  Handles Data & Logic                   │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  MongoDB                                │
│  Port 27017                             │
│  Stores Data                            │
└─────────────────────────────────────────┘
```

## If Frontend Won't Start

### Error: "npm: command not found"
```bash
# Install Node.js first
brew install node
```

### Error: "Cannot find module"
```bash
cd "bright-spark-route-main copy"
npm install
npm run dev
```

### Error: "Port 5173 already in use"
```bash
# Kill whatever is using port 5173
lsof -i :5173
kill -9 <PID>

# Then start again
npm run dev
```

## Quick Test

After starting frontend, test these URLs:

1. ✅ http://localhost:5173 (should show login page)
2. ✅ http://localhost:5173/staff (should show staff dashboard)
3. ✅ http://localhost:5173/student (should show student dashboard)
4. ❌ http://localhost:8080 (wrong port - ignore this)

## Still Having Issues?

Run the diagnostic:
```bash
./diagnose.sh
```

It will tell you exactly what's wrong.
