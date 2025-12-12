#!/bin/bash

# SnapDev Backend Stop Script
# Gracefully stops all backend services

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

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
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

print_header "SnapDev Backend Shutdown"

# Stop Docker services
print_info "Stopping Docker services..."

if docker-compose ps | grep -q "Up"; then
    docker-compose down
    print_success "Docker services stopped"
else
    print_info "No Docker services running"
fi

# Kill any running uvicorn processes
print_info "Checking for running API server..."
UVICORN_PIDS=$(pgrep -f "uvicorn app.main:app")

if [ -n "$UVICORN_PIDS" ]; then
    print_info "Stopping API server processes..."
    echo "$UVICORN_PIDS" | xargs kill -TERM 2>/dev/null
    sleep 2
    
    # Force kill if still running
    UVICORN_PIDS=$(pgrep -f "uvicorn app.main:app")
    if [ -n "$UVICORN_PIDS" ]; then
        print_warning "Force stopping API server..."
        echo "$UVICORN_PIDS" | xargs kill -9 2>/dev/null
    fi
    print_success "API server stopped"
else
    print_info "No API server processes found"
fi

# Kill any running Celery processes (if running locally)
print_info "Checking for local Celery workers..."
CELERY_PIDS=$(pgrep -f "celery.*worker")

if [ -n "$CELERY_PIDS" ]; then
    print_info "Stopping Celery workers..."
    echo "$CELERY_PIDS" | xargs kill -TERM 2>/dev/null
    sleep 2
    
    # Force kill if still running
    CELERY_PIDS=$(pgrep -f "celery.*worker")
    if [ -n "$CELERY_PIDS" ]; then
        print_warning "Force stopping Celery workers..."
        echo "$CELERY_PIDS" | xargs kill -9 2>/dev/null
    fi
    print_success "Celery workers stopped"
else
    print_info "No local Celery workers found"
fi

# Optional: Remove volumes
read -p "$(echo -e ${YELLOW}Do you want to remove Docker volumes (this will delete all data)? [y/N]:${NC} )" -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_warning "Removing Docker volumes..."
    docker-compose down -v
    print_success "Volumes removed"
fi

print_header "Shutdown Complete"
print_success "All backend services have been stopped"
echo ""
print_info "To start the backend again, run: ./start.sh or ./quick-start.sh"