#!/bin/bash

echo "🚀 Starting Academic Platform (Backend + Frontend)"
echo "=================================================="
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start backend in background
echo "1️⃣  Starting Backend..."
./start-backend.sh &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"

# Wait for backend to start
sleep 5

# Start frontend in background
echo ""
echo "2️⃣  Starting Frontend..."
./start-frontend.sh &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

echo ""
echo "✅ All services started!"
echo "=================================================="
echo ""
echo "📍 Access Points:"
echo "   • Frontend:  http://localhost:5173"
echo "   • Staff:     http://localhost:5173/staff"
echo "   • Student:   http://localhost:5173/student"
echo "   • Backend:   http://localhost:8010"
echo "   • API Docs:  http://localhost:8010/docs"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
