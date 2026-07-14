#!/bin/bash
# AbletonAI Studio - Start Script

echo "🎵 Starting AbletonAI Studio..."
echo ""

# Start Ollama (if not running)
if ! pgrep -x "ollama" > /dev/null; then
    echo "🤖 Starting Ollama..."
    ollama serve &
    sleep 2
fi

# Start Backend
echo "🔧 Starting Backend (FastAPI)..."
cd backend
source venv/bin/activate 2>/dev/null || true
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
cd ..

# Start Frontend
echo "🌐 Starting Frontend (Next.js)..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ AbletonAI Studio running!"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Trap Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" SIGINT SIGTERM
wait
