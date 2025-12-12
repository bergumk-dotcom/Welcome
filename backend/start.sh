#!/bin/bash

# SnapDev Backend Startup Script
# This script starts all backend services with full checks and setup

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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

print_header "SnapDev Backend Startup"

# Step 1: Check Prerequisites
print_info "Checking prerequisites..."

# Check Python
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python $PYTHON_VERSION found"

# Check Docker
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi
print_success "Docker found"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not installed"
    exit 1
fi
print_success "Docker Compose found"

# Step 2: Check Environment File
print_info "Checking environment configuration..."
if [ ! -f ".env" ]; then
    print_warning ".env file not found, creating from .env.example..."
    cp .env.example .env
    print_success "Created .env file - please review and update if needed"
else
    print_success ".env file exists"
fi

# Step 3: Check Virtual Environment
print_info "Checking Python virtual environment..."
if [ ! -d "venv" ]; then
    print_warning "Virtual environment not found, creating..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
source venv/bin/activate
print_success "Virtual environment activated"

# Step 4: Install/Update Dependencies
print_info "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
print_success "Dependencies installed"

# Step 5: Start Docker Services
print_header "Starting Docker Services"

print_info "Starting PostgreSQL, Redis, and Elasticsearch..."
docker-compose up -d postgres redis elasticsearch

# Wait for services to be healthy
print_info "Waiting for services to be ready..."
sleep 5

# Check PostgreSQL
print_info "Checking PostgreSQL..."
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U snapdev &> /dev/null; then
        print_success "PostgreSQL is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "PostgreSQL failed to start"
        exit 1
    fi
    sleep 2
done

# Check Redis
print_info "Checking Redis..."
for i in {1..30}; do
    if docker-compose exec -T redis redis-cli ping &> /dev/null; then
        print_success "Redis is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Redis failed to start"
        exit 1
    fi
    sleep 2
done

# Check Elasticsearch
print_info "Checking Elasticsearch..."
for i in {1..60}; do
    if curl -s http://localhost:9200/_cluster/health &> /dev/null; then
        print_success "Elasticsearch is ready"
        break
    fi
    if [ $i -eq 60 ]; then
        print_error "Elasticsearch failed to start"
        exit 1
    fi
    sleep 2
done

# Step 6: Run Database Migrations
print_header "Database Setup"

print_info "Running database migrations..."
alembic upgrade head
print_success "Migrations completed"

# Step 7: Seed Data (Optional)
if [ -f "scripts/seed_data.py" ]; then
    read -p "$(echo -e ${YELLOW}Would you like to seed the database with sample data? [y/N]:${NC} )" -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Seeding database..."
        python scripts/seed_data.py
        print_success "Database seeded"
    fi
fi

# Step 8: Start Celery Workers
print_header "Starting Background Workers"

print_info "Starting Celery workers..."
docker-compose up -d celery-worker celery-beat flower
sleep 3
print_success "Celery workers started"

# Step 9: Start FastAPI Server
print_header "Starting FastAPI Server"

print_info "Starting development server..."
print_info "Server will start on http://localhost:8000"
print_info "Press Ctrl+C to stop the server"
echo ""

# Start the server (this will run in foreground)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000