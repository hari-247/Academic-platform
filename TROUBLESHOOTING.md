# Troubleshooting: "Unable to Connect to Server"

## Quick Checklist

### 1. Is the Backend Running?

**Check if backend is running:**
```bash
# In terminal, run:
curl http://localhost:8000/health
```

**Expected response:**
```json
{"status":"ok"}
```

**If you get "Connection refused"**, the backend is not running. Start it:
```bash
cd /path/to/your/project
uvicorn app.main:app --reload --port 8000
```

### 2. Is MongoDB Running?

The backend needs MongoDB to be running.

**Check MongoDB status:**
```bash
# On macOS with Homebrew:
brew services list | grep mongodb

# Or try connecting:
mongosh
```

**If MongoDB is not running, start it:**
```bash
# On macOS with Homebrew:
brew services start mongodb-community

# Or manually:
mongod --config /usr/local/etc/mongod.conf
```

### 3. Check Frontend Configuration

**Verify .env file exists:**
```bash
cd "bright-spark-route-main copy"
cat .env
```

**Should contain:**
```
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

**If .env doesn't exist or is wrong, create/update it:**
```bash
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
echo "VITE_API_TIMEOUT=30000" >> .env
```

### 4. Restart Frontend After .env Changes

**Important:** Vite requires restart after .env changes!

```bash
# Stop the frontend (Ctrl+C)
# Then restart:
npm run dev
```

### 5. Check Browser Console

Open browser DevTools (F12) and check the Console tab for errors:

**Look for:**
- `[API] GET http://localhost:8000/...` - Shows API calls
- Network errors or CORS errors
- Any red error messages

### 6. Check Network Tab

In browser DevTools, go to Network tab:
- Refresh the page
- Look for failed requests (red)
- Click on failed request to see details
- Check if it's trying to connect to the right URL

## Common Issues & Solutions

### Issue 1: Backend Not Running
**Symptom:** "Unable to connect to server"

**Solution:**
```bash
# Terminal 1 - Start Backend
cd /path/to/your/project
uvicorn app.main:app --reload --port 8000
```

**You should see:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Issue 2: MongoDB Not Running
**Symptom:** Backend starts but crashes or shows MongoDB connection errors

**Solution:**
```bash
# Start MongoDB
brew services start mongodb-community

# Verify it's running
brew services list | grep mongodb
```

### Issue 3: Port Already in Use
**Symptom:** "Address already in use" when starting backend

**Solution:**
```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process (replace PID with actual process ID)
kill -9 PID

# Or use a different port
uvicorn app.main:app --reload --port 8001

# Then update frontend .env:
VITE_API_BASE_URL=http://localhost:8001
```

### Issue 4: CORS Errors
**Symptom:** "CORS policy" errors in browser console

**Solution:** Already configured! But if you see CORS errors:
1. Make sure backend is running on port 8000
2. Make sure frontend is running on port 5173
3. Restart both backend and frontend

### Issue 5: .env Not Loaded
**Symptom:** API calls go to wrong URL or undefined

**Solution:**
1. Verify .env file exists in `bright-spark-route-main copy/` directory
2. Restart frontend (Ctrl+C, then `npm run dev`)
3. Check browser console for: `API Client initialized with base URL: http://localhost:8000`

## Step-by-Step Startup Process

### Terminal 1 - MongoDB
```bash
# Start MongoDB (if not already running)
brew services start mongodb-community

# Verify
mongosh
# Should connect successfully
# Type 'exit' to quit
```

### Terminal 2 - Backend
```bash
# Navigate to project root
cd /path/to/your/project

# Activate virtual environment (if using one)
source .venv/bin/activate

# Start backend
uvicorn app.main:app --reload --port 8000

# Wait for: "Application startup complete."
```

### Terminal 3 - Frontend
```bash
# Navigate to frontend directory
cd "bright-spark-route-main copy"

# Install dependencies (first time only)
npm install

# Start frontend
npm run dev

# Wait for: "Local: http://localhost:5173/"
```

### Browser
```
Open: http://localhost:5173
```

## Verify Everything is Working

### 1. Test Backend Health
```bash
curl http://localhost:8000/health
# Should return: {"status":"ok"}
```

### 2. Test Backend API
```bash
curl http://localhost:8000/staff/subjects
# Should return: JSON array of subjects
```

### 3. Test Frontend
- Open http://localhost:5173
- Click "Staff" or "Student"
- Check browser console (F12)
- Should see: `[API] GET http://localhost:8000/...`
- Should NOT see: "Unable to connect to server"

## Still Having Issues?

### Check Logs

**Backend logs:**
- Look at Terminal 2 where backend is running
- Check for error messages
- Look for MongoDB connection errors

**Frontend logs:**
- Open browser DevTools (F12)
- Check Console tab for errors
- Check Network tab for failed requests

### Common Error Messages

**"ModuleNotFoundError: No module named 'pymongo'"**
```bash
pip install -r requirements.txt
```

**"Connection refused"**
- Backend is not running
- Wrong port number
- Firewall blocking connection

**"EADDRINUSE: address already in use"**
- Port is already taken
- Kill the process or use different port

## Quick Test Script

Save this as `test-connection.sh`:

```bash
#!/bin/bash

echo "Testing Backend Connection..."
echo ""

echo "1. Testing health endpoint..."
curl -s http://localhost:8000/health
echo ""
echo ""

echo "2. Testing subjects endpoint..."
curl -s http://localhost:8000/staff/subjects | head -c 200
echo ""
echo ""

echo "3. Testing students endpoint..."
curl -s http://localhost:8000/staff/students | head -c 200
echo ""
echo ""

echo "If you see JSON responses above, backend is working!"
```

Run it:
```bash
chmod +x test-connection.sh
./test-connection.sh
```

## Need More Help?

1. Check what's in browser console (F12 → Console)
2. Check what's in Network tab (F12 → Network)
3. Check backend terminal for errors
4. Verify MongoDB is running: `brew services list | grep mongodb`
5. Verify backend is running: `curl http://localhost:8000/health`
