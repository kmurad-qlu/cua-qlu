#!/bin/bash

# Run this script from a terminal on your desktop (not SSH)
# It will set up the display environment and start the computer server

echo "Setting up X display access..."

# Set the DISPLAY variable
export DISPLAY=:1

# Find and set the XAUTHORITY file
if [ -f "$HOME/.Xauthority" ]; then
    export XAUTHORITY="$HOME/.Xauthority"
elif [ -f "/run/user/$(id -u)/gdm/Xauthority" ]; then
    export XAUTHORITY="/run/user/$(id -u)/gdm/Xauthority"
else
    echo "Warning: Could not find Xauthority file"
fi

echo "DISPLAY=$DISPLAY"
echo "XAUTHORITY=$XAUTHORITY"
echo ""
echo "Starting computer server..."
echo "Press Ctrl+C to stop"
echo ""

cd /home/khawajamurad/newssd/cua
python -m computer_server

