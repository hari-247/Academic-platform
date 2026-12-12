#!/bin/bash

echo "🔄 Force Restarting Backend..."
echo ""

# Kill all uvicorn processes
echo "Stopping old backend processes..."
pkill -9 -f "uvicorn app.main:app" 2>/dev/null
sleep 2

# Kill anything on port 8010
echo "Clearing port 8010..."
lsof -i :8010 | grep LISTEN | awk '{print $2}' | xargs kill -9 2>/dev/null
sleep 1

echo "✅ Old processes stopped"
echo ""

# Start fresh
echo "Starting new backend..."
./start-backend.sh
