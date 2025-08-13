#!/bin/bash

# Slopify Music Player Autostart Script
# This script launches the Slopify music player on system startup

# Set the working directory to the script location
cd "$(dirname "$0")"

# Log file for debugging
LOG_FILE="$HOME/.slopify-autostart.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Create log file if it doesn't exist
touch "$LOG_FILE"

# Log startup
log_message "Starting Slopify Music Player..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    log_message "ERROR: Python3 is not installed or not in PATH"
    exit 1
fi

# Check if the main script exists
if [ ! -f "slopify.py" ]; then
    log_message "ERROR: slopify.py not found in $(pwd)"
    exit 1
fi

# Check if required dependencies are installed
log_message "Checking dependencies..."

# Check PyQt6
if ! python3 -c "import PyQt6" 2>/dev/null; then
    log_message "WARNING: PyQt6 not found. Please install with: sudo pacman -S python-pyqt6"
fi

# Check pygame
if ! python3 -c "import pygame" 2>/dev/null; then
    log_message "WARNING: pygame not found. Please install with: sudo pacman -S python-pygame"
fi

# Check mutagen
if ! python3 -c "import mutagen" 2>/dev/null; then
    log_message "WARNING: mutagen not found. Please install with: sudo pacman -S python-mutagen"
fi

# Check Pillow
if ! python3 -c "import PIL" 2>/dev/null; then
    log_message "WARNING: Pillow not found. Please install with: sudo pacman -S python-pillow"
fi

# Wait a bit for the desktop environment to fully load
sleep 2

# Launch Slopify
log_message "Launching Slopify with random song playback..."
python3 slopify.py

# Log exit
log_message "Slopify exited with code $?"
