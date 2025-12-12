#!/bin/bash

# SnapDev Backend Quick Start Script
# Simplified startup for development - starts only essential services

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${BLUE}ℹ ${NC}$1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_header() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo ""
}

# Check if running from backend directory
if [ ! -f "requirements.txt" ]; then
    print_error "Please run this script from the backend directory"
    exit 1
fi

print_header "SnapDev Backend Quick Start"

# Check .env file
if [ ! -f ".env" ]; then
    print_info "Creating .env file from template..."
    cp .env.example .env
    print_success ".env file created"
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    print_success "Virtual environment activated"
else
    print_info "No virtual environment found - using system Python"
fi

# Start Docker services
print_info "Starting Docker services..."
docker-compose up -d postgres redis elasticsearch

# Quick health check
print_info "Waiting for services (15 seconds)..."
sleep 15

# Run migrations
print_info "Running database migrations..."
alembic upgrade head 2>/dev/null || print_error "Migrations failed (may need to install dependencies)"

# Start server
print_header "Starting Server"
print_info "API will be available at: http://localhost:8000"
print_info "API Docs: http://localhost:8000/docs"
print_info "Press Ctrl+C to stop"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000