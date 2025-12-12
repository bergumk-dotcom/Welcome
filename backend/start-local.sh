#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored status messages
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command succeeded
check_status() {
    if [ $? -eq 0 ]; then
        print_status "$1"
    else
        print_error "$2"
        exit 1
    fi
}

# Change to backend directory
cd "$(dirname "$0")"
print_status "Working directory: $(pwd)"

# Step 1: Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    print_status "Virtual environment not found. Creating new virtual environment..."
    python3 -m venv venv
    check_status "Virtual environment created successfully" "Failed to create virtual environment"
else
    print_status "Virtual environment already exists"
fi

# Step 2: Activate virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate
check_status "Virtual environment activated" "Failed to activate virtual environment"

# Verify we're using the venv Python
print_status "Using Python: $(which python)"
print_status "Python version: $(python --version)"

# Step 3: Install/Update dependencies
print_status "Installing dependencies from requirements.txt..."
python -m pip install --upgrade pip
check_status "pip upgraded successfully" "Failed to upgrade pip"

python -m pip install -r requirements.txt
check_status "Dependencies installed successfully" "Failed to install dependencies"

# Step 4: Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Please create one based on .env.example"
    if [ -f ".env.example" ]; then
        print_status "You can copy .env.example to .env and update the values"
        print_status "Run: cp .env.example .env"
    fi
    print_error "Cannot proceed without .env file"
    exit 1
else
    print_status ".env file found"
fi

# Step 5: Run database migrations
print_status "Running database migrations..."
python -m alembic upgrade head
check_status "Database migrations completed successfully" "Failed to run database migrations"

# Step 6: Start the FastAPI server
print_status "Starting FastAPI server..."
print_status "Server will be available at: http://0.0.0.0:8000"
print_status "API documentation will be available at: http://0.0.0.0:8000/docs"
print_status "Press Ctrl+C to stop the server"
echo ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000