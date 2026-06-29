#!/bin/bash

# Vagabond AI - Complete Launch Script
# Starts both backend and frontend

set -e

echo "🌍 Launching Vagabond AI..."
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check services
echo -e "${YELLOW}Checking services...${NC}"
REDIS=$(docker ps | grep redis-travel | wc -l)
OLLAMA=$(lsof -i :11434 2>/dev/null | wc -l)

if [ $REDIS -eq 0 ]; then
    echo -e "${YELLOW}⚠️  Redis not running. Starting...${NC}"
    docker start redis-travel || docker run --name redis-travel -p 6379:6379 -d redis:8.0.3
fi

if [ $OLLAMA -eq 0 ]; then
    echo -e "${YELLOW}⚠️  Ollama not running. Please start in another terminal:${NC}"
    echo -e "${BLUE}   ollama${NC}"
    echo ""
fi

echo -e "${GREEN}✅ Services ready${NC}"
echo ""

# Backend
echo -e "${BLUE}[Terminal 1] Starting Backend API...${NC}"
echo "Run in another terminal:"
echo -e "${YELLOW}cd /Users/josephahn/Downloads/lola${NC}"
echo -e "${YELLOW}export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1${NC}"
echo -e "${YELLOW}uvicorn backend_api:app --reload --port 8000${NC}"
echo ""

# Frontend
echo -e "${BLUE}[Terminal 2] Starting Frontend...${NC}"
cd "/Users/josephahn/Downloads/lola/Transform to Travel App"

if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    npm install
fi

echo -e "${GREEN}✅ Starting React app...${NC}"
echo ""
npm run dev
