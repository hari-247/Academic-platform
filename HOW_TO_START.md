# How to Start the Servers

## Quick Start (3 Steps)

### Step 1: Start MongoDB (if not running)

```bash
# Check if MongoDB is running
mongosh

# If not running, start it (macOS with Homebrew)
brew services start mongodb-community

# Or start manually
mongod --config /usr/local/etc/mongod.conf
```

### Step 2: Start Backend Server

Open a new terminal window:

```bash
# Navigate to backend directory
cd "/Users/hariharasudhan/Documents/academic_platform_backend copy"

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the backend server
uvicorn app.main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
```

**Backend is now running at: http://localhost:8000**

### Step 3: Start Frontend Server

Open another new terminal window:

```bash
# Navigate to frontend directory
cd "/Users/hariharasudhan/Documents/bright-spark-route-main copy"

# Install dependencies (first time only)
npm install

# Start the frontend server
npm run dev
```

You should see:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

**Frontend is now running at: http://localhost:5173**

---

## Access the Application

Open your browser and go to:

- **Student Portal**: http://localhost:5173/student
- **Staff Portal**: http://localhost:5173/staff
- **Backend API**: http://localhost:8000/docs (API documentation)

---

## Troubleshooting

### Backend Issues

**Error: "No module named 'pymongo'"**
```bash
# Install dependencies
pip install -r requirements.txt
```

**Error: "MongoDB connection failed"**
```bash
# Start MongoDB
brew services start mongodb-community
```

**Error: "Port 8000 already in use"**
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

### Frontend Issues

**Error: "vite: command not found"**
```bash
# Install dependencies
npm install
```

**Error: "Port 5173 already in use"**
```bash
# Kill the process
lsof -ti:5173 | xargs kill -9

# Or Vite will automatically use next available port
```

---

## Stop the Servers

To stop any server, press `Ctrl+C` in its terminal window.

---

## Optional: Add YouTube API Key

For video recommendations to work with real YouTube videos:

1. Get API key from: https://console.cloud.google.com/
2. Create `.env` file in backend directory:
   ```bash
   cd "/Users/hariharasudhan/Documents/academic_platform_backend copy"
   nano .env
   ```
3. Add this line:
   ```
   YOUTUBE_API_KEY=your_api_key_here
   ```
4. Save and restart backend server

---

## Development Workflow

**Typical workflow:**

1. Start MongoDB (once)
2. Start Backend (Terminal 1)
3. Start Frontend (Terminal 2)
4. Open browser to http://localhost:5173
5. Make changes to code
6. Both servers auto-reload on file changes

**To restart everything:**
- Press `Ctrl+C` in each terminal
- Run the start commands again

---

## Quick Commands Reference

```bash
# Backend
cd "/Users/hariharasudhan/Documents/academic_platform_backend copy"
uvicorn app.main:app --reload --port 8000

# Frontend
cd "/Users/hariharasudhan/Documents/bright-spark-route-main copy"
npm run dev

# MongoDB
brew services start mongodb-community
brew services stop mongodb-community
```

---

That's it! You're ready to develop! 🚀
