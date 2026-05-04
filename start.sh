#!/bin/bash

# College Complaint Management System - Startup Script
# This script sets up and starts the application

echo "=== College Complaint Management System Startup ==="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p instance
mkdir -p logs
mkdir -p uploads
mkdir -p models

# Initialize database
echo "Initializing database..."
python init_db.py

# Start the application
echo "Starting application..."
echo "Access the application at: http://localhost:5000"
echo "Press Ctrl+C to stop the application"

# Run the Flask application
python run.py
