#!/bin/bash

echo ""
echo "██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗"
echo "██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║"
echo "██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║"
echo "██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║"
echo "╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║"
echo " ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝"
echo ""
echo "Starting ULTRON AI Assistant..."
echo ""

# Change to script directory
cd "$(dirname "$0")"

# Check for virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated."
fi

# Start ULTRON
python3 ultron.py
