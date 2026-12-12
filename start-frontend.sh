#!/bin/bash

echo "🎨 Starting Academic Platform Frontend..."
echo ""

# Check if frontend directory exists
if [ ! -d "bright-spark-route-main copy" ]; then
    echo "❌ Frontend directory not found!"
    echo "Expected: bright-spark-route-main copy"
    exit 1
fi

cd "bright-spark-route-main copy"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

echo ""
echo "🚀 Starting Vite dev server..."
echo "📍 Frontend URL: http://localhost:5173"
echo "👨‍💼 Staff Portal: http://localhost:5173/staff"
echo "👨‍🎓 Student Portal: http://localhost:5173/student"
echo "🔌 Connecting to Backend: http://localhost:8010"
echo ""

# Start the frontend
npm run dev
