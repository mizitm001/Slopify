#!/bin/bash

# Slopify Music Player Launcher
# A local music player with Spotify-like interface

echo "🎵 Starting Slopify Music Player..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
python3 -c "import PyQt6, pygame, mutagen, PIL" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing required packages..."
    pip3 install -r requirements.txt
fi

# Run the application
echo "🚀 Launching Slopify..."
python3 slopify.py

