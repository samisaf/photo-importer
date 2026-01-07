#!/bin/bash
# Make sure to run chmod +x run_import.sh first
# Change directory to the script's location
cd "$(dirname "$0")"

echo "Starting Photo Import..."
echo "---------------------------------"

# Run the python script
python3 photo_importer.py

echo ""
echo "---------------------------------"
read -p "Press enter to close"