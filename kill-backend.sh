#!/bin/bash

echo "🛑 Killing backend processes on port 8010..."

# Get PIDs and kill them
PIDS=$(lsof -i :8010 | grep LISTEN | awk '{print $2}' | sort -u)

if [ -z "$PIDS" ]; then
    echo "No processes found on port 8010"
else
    echo "Found processes: $PIDS"
    for PID in $PIDS; do
        echo "Killing PID $PID..."
        kill -9 $PID
    done
    echo "✅ All backend processes killed"
fi

sleep 1
echo ""
echo "Port 8010 is now free. You can run ./start-backend.sh"
