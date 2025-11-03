#!/bin/bash
# CampusOps Mini ERP - Quick Start Script

echo "==========================================="
echo "CampusOps Mini ERP - Phase 2 Backend"
echo "==========================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not installed."
    exit 1
fi

# Install dependencies if needed
echo "Installing dependencies..."
pip3 install fastapi uvicorn pydantic requests

# Start the server
echo "Starting CampusOps Mini ERP API server..."
echo "Server will be available at: http://localhost:8001"
echo "API Documentation: http://localhost:8001/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd "$(dirname "$0")"
python3 -c "
import uvicorn
import sys
sys.path.append('backend')
from main import app
uvicorn.run(app, host='0.0.0.0', port=8001)
"