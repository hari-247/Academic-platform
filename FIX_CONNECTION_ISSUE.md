# 🔧 Connection Issue - FIXED!

## What Was Wrong

1. ❌ Frontend was configured for port **8080** (should be 5173)
2. ❌ Frontend was trying to connect to backend on port **8000** (should be 8010)

## What I Fixed

1. ✅ Updated `bright-spark-route-main copy/vite.config.ts` - Changed port from 8080 to 5173
2. ✅ Updated `bright-spark-route-main copy/.env` - Changed API URL from 8000 to 8010

## What You Need to Do Now

### Step 1: Stop Any Running Frontend

If you have a frontend running, stop it (Ctrl+C in that terminal)

### Step 2: Start the Frontend

```bash
./start-frontend.sh
```

You should see:
```
🚀 Starting Vite dev server...
📍 Frontend URL: http://localhost:5173
👨‍💼 Staff Portal: http://localhost:5173/staff
👨‍🎓 Student Portal: http://localhost:5173/student
🔌 Connecting to Backend: http://localhost:8010

  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
```

### Step 3: Open Your Browser

Go to: **http://localhost:5173/staff**

### Step 4: Test the Connection

1. You should see the login page
2. Login with:
   - Username: `staff_demo`
   - Password: `SET_LOCALLY`
3. Try uploading the student file

## Verify Everything is Working

Run these commands to check:

```bash
# Check backend (should return {"status":"ok"})
curl http://localhost:8010/health

# Check frontend (should return HTML)
curl http://localhost:5173

# See what's running
lsof -i :5173  # Frontend
lsof -i :8010  # Backend
```

## Current Configuration

| Service | Port | URL |
|---------|------|-----|
| Backend | 8010 | http://localhost:8010 |
| Frontend | 5173 | http://localhost:5173 |
| MongoDB | 27017 | mongodb://localhost:27017 |

## If You Still Get "Unable to Connect"

1. **Check backend is running:**
   ```bash
   curl http://localhost:8010/health
   ```
   Should return: `{"status":"ok"}`

2. **Check frontend is running:**
   ```bash
   curl http://localhost:5173
   ```
   Should return HTML

3. **Check browser console (F12):**
   - Look for any error messages
   - Check the Network tab for failed requests

4. **Restart everything:**
   ```bash
   ./stop-all.sh
   ./start-all.sh
   ```

## Common Issues

### "Port 5173 already in use"
```bash
# Kill whatever is using it
lsof -i :5173 | grep LISTEN | awk '{print $2}' | xargs kill -9

# Then start again
./start-frontend.sh
```

### "CORS error in browser"
The backend already has CORS configured for localhost:5173, so this shouldn't happen. If it does, check that the backend is running on port 8010.

### "404 Not Found"
Make sure you're accessing:
- http://localhost:5173/staff (NOT 8080)
- Backend on http://localhost:8010 (NOT 8000)

## Summary

The issue was a port mismatch:
- Frontend was on 8080, trying to reach backend on 8000
- But backend is actually on 8010
- And we want frontend on 5173

Now everything is aligned:
- Frontend: 5173 → Backend: 8010 ✅
