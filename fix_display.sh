#!/bin/bash

# Automatic X Display Fixer for Computer Server
# This script tries to detect and configure X display access

echo "================================================"
echo "    X Display Configuration Helper"
echo "================================================"
echo ""

# Check if we're in SSH
if [ -n "$SSH_CONNECTION" ] || [ -n "$SSH_CLIENT" ]; then
    echo "⚠️  You are in an SSH session!"
    echo ""
    echo "For best results, run the computer server from a terminal"
    echo "on the actual desktop where Edge browser is open."
    echo ""
    echo "Options:"
    echo "  1. Open a terminal on the desktop (Ctrl+Alt+T)"
    echo "  2. Run: cd $(pwd) && ./run_server_local.sh"
    echo ""
    read -p "Do you want to try setting up display access anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Exiting. Please run from desktop terminal."
        exit 1
    fi
fi

echo "Detecting X display..."
echo ""

# Find X display sockets
DISPLAYS=$(ls /tmp/.X11-unix/X* 2>/dev/null | sed 's/.*X/:/g')

if [ -z "$DISPLAYS" ]; then
    echo "❌ No X displays found!"
    echo ""
    echo "Possible reasons:"
    echo "  - No graphical session is running"
    echo "  - You need to be on the desktop machine"
    echo "  - The display server is not started"
    echo ""
    exit 1
fi

echo "Found displays:"
for disp in $DISPLAYS; do
    echo "  - $disp"
done
echo ""

# Try each display
for DISPLAY_NUM in $DISPLAYS; do
    echo "Testing display $DISPLAY_NUM..."
    
    export DISPLAY=$DISPLAY_NUM
    
    # Try to find Xauthority
    MY_UID=$(id -u)
    POSSIBLE_XAUTH=(
        "$HOME/.Xauthority"
        "/run/user/$MY_UID/gdm/Xauthority"
        "/run/user/$MY_UID/.mutter-Xwaylandauth.*"
    )
    
    for xauth in "${POSSIBLE_XAUTH[@]}"; do
        for file in $xauth; do
            if [ -f "$file" ]; then
                export XAUTHORITY="$file"
                break 2
            fi
        done
    done
    
    # Test if display works
    if timeout 2 xdpyinfo >/dev/null 2>&1; then
        echo "✓ Display $DISPLAY_NUM is accessible!"
        echo ""
        echo "Configuration:"
        echo "  DISPLAY=$DISPLAY"
        echo "  XAUTHORITY=$XAUTHORITY"
        echo ""
        
        # Save to file
        cat > /tmp/cua_display_env.sh << EOF
export DISPLAY=$DISPLAY
export XAUTHORITY=$XAUTHORITY
EOF
        
        echo "✓ Saved configuration to /tmp/cua_display_env.sh"
        echo ""
        echo "To use this configuration, run:"
        echo "  source /tmp/cua_display_env.sh"
        echo "  python -m computer_server"
        echo ""
        read -p "Start computer server now? (y/n) " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "Starting computer server..."
            python -m computer_server
        fi
        exit 0
    fi
done

echo "❌ Could not access any display!"
echo ""
echo "You may need to:"
echo "  1. Run this from a terminal on the desktop (not SSH)"
echo "  2. Get permission from the display owner"
echo "  3. Use SSH with X11 forwarding: ssh -X"
echo ""
echo "For more help, read: SSH_DISPLAY_FIX.md"
exit 1

