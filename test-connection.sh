#!/bin/bash

echo "🔍 Testing Backend and Frontend Connection..."
echo ""

# Test Backend
echo "1️⃣  Testing Backend (http://localhost:8010)..."
BACKEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8010/health 2>&1)

if [ "$BACKEND_RESPONSE" = "200" ]; then
    echo "   ✅ Backend is running and responding"
    curl -s http://localhost:8010/health | jq . 2>/dev/null || curl -s http://localhost:8010/health
else
    echo "   ❌ Backend is NOT responding (HTTP $BACKEND_RESPONSE)"
    echo "   Run: ./start-backend.sh"
fi

echo ""

# Test Frontend
echo "2️⃣  Testing Frontend (http://localhost:5173)..."
FRONTEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5173 2>&1)

if [ "$FRONTEND_RESPONSE" = "200" ]; then
    echo "   ✅ Frontend is running and responding"
else
    echo "   ❌ Frontend is NOT responding (HTTP $FRONTEND_RESPONSE)"
    echo "   Run: ./start-frontend.sh"
fi

echo ""

# Check ports
echo "3️⃣  Checking ports..."
if lsof -i :8010 | grep -q LISTEN; then
    echo "   ✅ Port 8010 (Backend) is in use"
else
    echo "   ❌ Port 8010 (Backend) is NOT in use"
fi

if lsof -i :5173 | grep -q LISTEN; then
    echo "   ✅ Port 5173 (Frontend) is in use"
else
    echo "   ❌ Port 5173 (Frontend) is NOT in use"
fi

echo ""

# Check MongoDB
echo "4️⃣  Checking MongoDB..."
if pgrep -x "mongod" > /dev/null; then
    echo "   ✅ MongoDB is running"
else
    echo "   ❌ MongoDB is NOT running"
    echo "   Run: brew services start mongodb-community"
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""

if [ "$BACKEND_RESPONSE" = "200" ] && [ "$FRONTEND_RESPONSE" = "200" ]; then
    echo "✅ Everything looks good!"
    echo ""
    echo "Access your application at:"
    echo "   • Staff Portal:  http://localhost:5173/staff"
    echo "   • Student Portal: http://localhost:5173/student"
    echo "   • API Docs:      http://localhost:8010/docs"
else
    echo "⚠️  Some services are not running."
    echo ""
    echo "Quick fix:"
    echo "   ./stop-all.sh"
    echo "   ./start-all.sh"
fi

echo ""
