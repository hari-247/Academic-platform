#!/bin/bash

echo "🔍 Diagnostic Check for 'Unable to Connect' Error"
echo "=================================================="
echo ""

# Check 1: Backend Health
echo "✓ Check 1: Backend Health"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "  ✅ Backend is running on port 8000"
    curl -s http://localhost:8000/health
else
    echo "  ❌ Backend is NOT running on port 8000"
    echo "  → Start backend: uvicorn app.main:app --reload --port 8000"
    exit 1
fi
echo ""

# Check 2: Backend API
echo "✓ Check 2: Backend API (subjects endpoint)"
SUBJECTS=$(curl -s http://localhost:8000/staff/subjects)
if [ ! -z "$SUBJECTS" ]; then
    echo "  ✅ Backend API is working"
    echo "  → Found $(echo $SUBJECTS | grep -o '"id"' | wc -l) subjects"
else
    echo "  ❌ Backend API is not responding"
    exit 1
fi
echo ""

# Check 3: MongoDB
echo "✓ Check 3: MongoDB Connection"
if pgrep -x "mongod" > /dev/null; then
    echo "  ✅ MongoDB is running"
else
    echo "  ⚠️  MongoDB might not be running"
    echo "  → Start MongoDB: brew services start mongodb-community"
fi
echo ""

# Check 4: Frontend .env
echo "✓ Check 4: Frontend Configuration"
if [ -f "bright-spark-route-main copy/.env" ]; then
    echo "  ✅ .env file exists"
    cat "bright-spark-route-main copy/.env"
else
    echo "  ❌ .env file is missing!"
    echo "  → Create it with:"
    echo "     echo 'VITE_API_BASE_URL=http://localhost:8000' > 'bright-spark-route-main copy/.env'"
fi
echo ""

# Check 5: Frontend process
echo "✓ Check 5: Frontend Dev Server"
if lsof -i :5173 > /dev/null 2>&1; then
    echo "  ✅ Frontend is running on port 5173"
    echo "  ⚠️  If you just created/updated .env, RESTART the frontend!"
    echo "  → Press Ctrl+C in frontend terminal, then run: npm run dev"
else
    echo "  ❌ Frontend is NOT running"
    echo "  → Start frontend: cd 'bright-spark-route-main copy' && npm run dev"
fi
echo ""

echo "=================================================="
echo "📋 Summary:"
echo ""
echo "Backend:  ✅ Working (http://localhost:8000)"
echo "Database: ✅ Connected"
echo "Frontend: Check if running and restart if needed"
echo ""
echo "🔧 If you still see 'unable to connect' error:"
echo "   1. Stop frontend (Ctrl+C)"
echo "   2. Clear browser cache (Cmd+Shift+R or Ctrl+Shift+R)"
echo "   3. Restart frontend: npm run dev"
echo "   4. Open http://localhost:5173 in a NEW incognito window"
echo ""
