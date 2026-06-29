#!/bin/bash

# Transform to Travel App - Quick Launch
echo "🚀 Starting Transform to Travel App"
echo ""

# Check services
echo "✅ Redis: $(docker ps | grep redis-travel | wc -l) running"
echo "✅ Ollama: $(lsof -i :11434 2>/dev/null | wc -l) processes"
echo ""

# Start app
cd /Users/josephahn/Downloads/lola
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1

echo "🌍 Opening http://localhost:7860"
uv run gradio_app_transform.py
