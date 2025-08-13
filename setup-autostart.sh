#!/bin/bash

# Slopify Autostart Setup Script
# This script sets up Slopify to start automatically on login

echo "🎵 Setting up Slopify Music Player Autostart..."

# Get the current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if we're in the right directory
if [ ! -f "$SCRIPT_DIR/slopify.py" ]; then
    echo "❌ Error: slopify.py not found in $SCRIPT_DIR"
    echo "Please run this script from the Slopify directory."
    exit 1
fi

# Create systemd user directory if it doesn't exist
SYSTEMD_USER_DIR="$HOME/.config/systemd/user"
mkdir -p "$SYSTEMD_USER_DIR"

# Copy the service file
echo "📋 Installing systemd service..."
cp "$SCRIPT_DIR/slopify.service" "$SYSTEMD_USER_DIR/"

# Update the service file with the correct path
sed -i "s|%h|$HOME|g" "$SYSTEMD_USER_DIR/slopify.service"

# Enable the service
echo "🔧 Enabling autostart service..."
systemctl --user enable slopify.service

# Reload systemd user daemon
systemctl --user daemon-reload

echo "✅ Autostart setup complete!"
echo ""
echo "📝 What was installed:"
echo "   • Service file: $SYSTEMD_USER_DIR/slopify.service"
echo "   • Autostart script: $SCRIPT_DIR/slopify-autostart.sh"
echo "   • Log file: $HOME/.slopify-autostart.log"
echo ""
echo "🎮 Commands you can use:"
echo "   • Start now: systemctl --user start slopify"
echo "   • Stop: systemctl --user stop slopify"
echo "   • Disable autostart: systemctl --user disable slopify"
echo "   • Check status: systemctl --user status slopify"
echo "   • View logs: journalctl --user -u slopify -f"
echo ""
echo "🎵 Slopify will now start automatically when you log in!"

