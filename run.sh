#!/bin/bash

# Employee Onboarding System - Quick Start Script

echo "=================================="
echo "Employee Onboarding OS Agent"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Check if dependencies are installed
if [ ! -f "venv/bin/flask" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found"
    echo "Copying .env.example to .env..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "Please edit .env with your API credentials before running:"
    echo "  nano .env"
    echo ""
    exit 1
fi

# Check if credentials.json exists
if [ ! -f "credentials.json" ]; then
    echo "⚠️  Warning: credentials.json not found"
    echo "Please download OAuth credentials from Google Cloud Console"
    echo "See SETUP_GUIDE.md for instructions"
    echo ""
    exit 1
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Quick configuration check
echo "Checking configuration..."
python check_config.py
if [ $? -ne 0 ]; then
    echo ""
    echo "Please fix configuration issues before running."
    exit 1
fi
echo ""

echo "Starting Flask application..."
echo "=================================="
echo ""
echo "Access the onboarding form at:"
echo "  http://localhost:5000"
echo ""
echo "Check health status:"
echo "  curl http://localhost:5000/health/detailed"
echo ""
echo "Test with demo mode:"
echo "  curl -X POST http://localhost:5000/demo"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run Flask app
python app.py
