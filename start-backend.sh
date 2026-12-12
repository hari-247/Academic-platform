#!/bin/bash

echo "🚀 Starting Academic Platform Backend..."
echo ""

# Check if MongoDB is running
echo "📊 Checking MongoDB..."
if ! pgrep -x "mongod" > /dev/null; then
    echo "⚠️  MongoDB is not running. Starting MongoDB..."
    brew services start mongodb-community
    sleep 2
else
    echo "✅ MongoDB is already running"
fi

# Activate virtual environment
if [ -d ".venv" ]; then
    echo "🐍 Activating virtual environment..."
    source .venv/bin/activate
else
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
fi

echo ""
echo "🔧 Starting FastAPI backend on port 8010..."
echo "📍 Backend API: http://localhost:8010"
echo "📚 API Docs: http://localhost:8010/docs"
echo ""

# Start the backend
uvicorn app.main:app --reload --port 8010
