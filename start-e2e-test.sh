#!/bin/bash

# E2E Test Setup Script
# This script initializes the database and starts both backend and frontend services

set -e  # Exit on error

echo "🚀 Starting E2E Test Setup..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

echo "📁 Project Root: $PROJECT_ROOT"
echo ""

# Step 1: Check Python virtual environment
echo "🔍 Step 1: Checking Python virtual environment..."
if [ ! -d "backend/venv" ]; then
    echo -e "${YELLOW}⚠️  Python virtual environment not found in backend/venv${NC}"
    echo "Creating virtual environment..."
    cd backend
    python3 -m venv venv
    cd "$PROJECT_ROOT"
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment exists${NC}"
fi

# Step 2: Check if dependencies are installed
echo ""
echo "🔍 Step 2: Checking backend dependencies..."
cd backend
if [ ! -f "venv/bin/activate" ] && [ ! -f "venv/Scripts/activate" ]; then
    echo -e "${RED}❌ Virtual environment not properly set up${NC}"
    echo "Run: cd backend && python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate

# Check if fastapi is installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Dependencies not installed${NC}"
    echo "Installing dependencies..."
    pip install -q -r requirements.txt
    echo -e "${GREEN}✅ Dependencies installed${NC}"
else
    echo -e "${GREEN}✅ Dependencies installed${NC}"
fi

cd "$PROJECT_ROOT"

# Step 3: Initialize database
echo ""
echo "🔍 Step 3: Initializing database..."
cd backend
if [ ! -f "data/stocks.db" ]; then
    echo "Creating database..."
    mkdir -p data
    python init_db.py
    echo -e "${GREEN}✅ Database created${NC}"
else
    echo -e "${GREEN}✅ Database exists${NC}"
fi
cd "$PROJECT_ROOT"

# Step 4: Check frontend dependencies
echo ""
echo "🔍 Step 4: Checking frontend dependencies..."
cd frontend
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}⚠️  Node modules not found${NC}"
    echo "Installing frontend dependencies..."
    echo "⚠️  Note: npm install may take several minutes..."
    npm install --silent
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
else
    echo -e "${GREEN}✅ Frontend dependencies exist${NC}"
fi
cd "$PROJECT_ROOT"

# Step 5: Start services in background
echo ""
echo "🚀 Step 5: Starting services..."
echo ""

# Check if services are already running
if lsof -i :8001 >/dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Backend already running on port 8001${NC}"
    echo "Stopping existing backend..."
    pkill -f "uvicorn main:app" || true
    sleep 2
fi

if lsof -i :3000 >/dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Frontend already running on port 3000${NC}"
    echo "Stopping existing frontend..."
    pkill -f "next dev" || true
    sleep 2
fi

# Start backend on port 8001
echo "🔧 Starting backend on port 8001..."
cd backend
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate
nohup uvicorn main:app --host 0.0.0.0 --port 8001 > backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"
cd "$PROJECT_ROOT"

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend started successfully
if curl -s http://localhost:8001/api/health > /dev/null; then
    echo -e "${GREEN}✅ Backend started successfully${NC}"
else
    echo -e "${RED}❌ Backend failed to start${NC}"
    echo "Check backend/backend.log for errors"
    exit 1
fi

# Start frontend on port 3000
echo "🔧 Starting frontend on port 3000..."
cd frontend
nohup npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"
cd "$PROJECT_ROOT"

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 10

# Check if frontend started successfully
if curl -s http://localhost:3000 > /dev/null; then
    echo -e "${GREEN}✅ Frontend started successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend may still be starting...${NC}"
    echo "Check frontend/frontend.log for details"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}✅ E2E Test Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "📍 Services:"
echo "  - Backend:  http://localhost:8001"
echo "  - Frontend: http://localhost:3000"
echo "  - API Docs: http://localhost:8001/docs"
echo ""
echo "📝 Process IDs:"
echo "  - Backend PID:  $BACKEND_PID"
echo "  - Frontend PID: $FRONTEND_PID"
echo ""
echo "📊 Logs:"
echo "  - Backend:  $PROJECT_ROOT/backend/backend.log"
echo "  - Frontend: $PROJECT_ROOT/frontend/frontend.log"
echo ""
echo "🛑 To stop services:"
echo "  - kill $BACKEND_PID  # Stop backend"
echo "  - kill $FRONTEND_PID # Stop frontend"
echo "  - Or run: pkill -f 'uvicorn main:app' && pkill -f 'next dev'"
echo ""
echo "▶️  Next steps:"
echo "  1. Open http://localhost:3000 in your browser"
echo "  2. Follow the E2E verification steps in e2e-verification-guide.md"
echo ""
