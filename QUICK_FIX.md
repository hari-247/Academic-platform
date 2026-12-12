# 🔧 Quick Fix: "Unable to Connect to Server"

## The Problem

Your backend dependencies are not installed. The backend needs `pymongo`, `fastapi`, and other packages to run.

## The Solution

Run these commands in order:

### Step 1: Install Backend Dependencies

```bash
# Make sure you're in the project root directory
cd /Users/hariharasudhan/Documents/academic_platform_backend\ copy

# Install all required packages
pip3 install -r requirements.txt
```

### Step 2: Start MongoDB

```bash
# Start MongoDB service
brew services start mongodb-community

# Verify it's running
brew services list | grep mongodb
```

### Step 3: Start Backend

```bash
# Use the startup script
./start-backend.sh

# OR manually:
uvicorn app.main:app --reload --port 8000
```

### Step 4: Start Frontend (in a new terminal)

```bash
# Navigate to frontend directory
cd "bright-spark-route-main copy"

# Start frontend
npm run dev
```

### Step 5: Open Browser

```
Go to: http://localhost:5173
```

## Expected Output

### Backend Terminal Should Show:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
API Client initialized with base URL: http://localhost:8000
INFO:     Application startup complete.
```

### Frontend Terminal Should Show:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

### Browser Console Should Show:
```
API Client initialized with base URL: http://localhost:8000
[API] GET http://localhost:8000/staff/subjects
[API] Response: [...]
```

## If You Still Get Errors

### Error: "No module named 'pymongo'"
```bash
pip3 install pymongo fastapi uvicorn python-dotenv pydantic httpx
```

### Error: "MongoDB connection failed"
```bash
# Check if MongoDB is running
brew services list | grep mongodb

# If not running, start it
brew services start mongodb-community
```

### Error: "Port 8000 already in use"
```bash
# Find what's using the port
lsof -i :8000

# Kill it (replace PID with actual number)
kill -9 PID
```

## Test if Backend is Working

```bash
# Test health endpoint
curl http://localhost:8000/health

# Should return:
{"status":"ok"}
```

## Complete Fresh Start

If nothing works, try this complete reset:

```bash
# 1. Stop everything
# Press Ctrl+C in all terminals

# 2. Install dependencies
cd /Users/hariharasudhan/Documents/academic_platform_backend\ copy
pip3 install -r requirements.txt

# 3. Start MongoDB
brew services start mongodb-community

# 4. Start backend (Terminal 1)
uvicorn app.main:app --reload --port 8000

# 5. Start frontend (Terminal 2)
cd "bright-spark-route-main copy"
npm run dev

# 6. Open browser
# Go to http://localhost:5173
```

That's it! Your "unable to connect to server" error should be fixed.
