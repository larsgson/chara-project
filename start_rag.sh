#!/bin/bash
# The Chara Project RAG System Startup Script

echo "Starting The Chara Project RAG System..."

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Set environment variables if .env file exists
if [ -f ".env" ]; then
    echo "Loading environment variables..."
    export $(cat .env | xargs)
fi

echo "Starting web interface..."
python web_interface.py
