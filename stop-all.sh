#!/bin/bash

echo "🛑 Stopping all Academic Platform services..."
echo ""

# Stop backend on port 8010
echo "Stopping backend (port 8010)..."
lsof -i :8010 | grep LISTEN | awk '{print $2}' | xargs kill -9 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ Backend stopped"
else
    echo "ℹ️  No backend running on port 8010"
fi

# Stop frontend on port 5173
echo "Stopping frontend (port 5173)..."
lsof -i :5173 | grep LISTEN | awk '{print $2}' | xargs kill -9 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✅ Frontend stopped"
else
    echo "ℹ️  No frontend running on port 5173"
fi

echo ""
echo "✅ All services stopped"
