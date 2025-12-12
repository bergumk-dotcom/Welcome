#!/bin/bash

# SnapDev Backend Verification Script
# Checks if all services are running and healthy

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

print_header "SnapDev Backend Verification"

ERRORS=0
WARNINGS=0

# Check Docker Services
print_header "Docker Services"

# PostgreSQL
print_info "Checking PostgreSQL..."
if docker-compose ps postgres | grep -q "Up"; then
    if docker-compose exec -T postgres pg_isready -U snapdev &> /dev/null; then
        print_success "PostgreSQL is running and healthy"
    else
        print_error "PostgreSQL is running but not ready"
        ((ERRORS++))
    fi
else
    print_error "PostgreSQL is not running"
    ((ERRORS++))
fi

# Redis
print_info "Checking Redis..."
if docker-compose ps redis | grep -q "Up"; then
    if docker-compose exec -T redis redis-cli ping &> /dev/null; then
        print_success "Redis is running and healthy"
    else
        print_error "Redis is running but not responding"
        ((ERRORS++))
    fi
else
    print_error "Redis is not running"
    ((ERRORS++))
fi

# Elasticsearch
print_info "Checking Elasticsearch..."
if docker-compose ps elasticsearch | grep -q "Up"; then
    if curl -s http://localhost:9200/_cluster/health &> /dev/null; then
        ES_STATUS=$(curl -s http://localhost:9200/_cluster/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
        if [ "$ES_STATUS" = "green" ] || [ "$ES_STATUS" = "yellow" ]; then
            print_success "Elasticsearch is running (status: $ES_STATUS)"
        else
            print_warning "Elasticsearch is running but status is: $ES_STATUS"
            ((WARNINGS++))
        fi
    else
        print_error "Elasticsearch is running but not responding"
        ((ERRORS++))
    fi
else
    print_error "Elasticsearch is not running"
    ((ERRORS++))
fi

# Check Celery Workers
print_header "Background Workers"

if docker-compose ps celery-worker | grep -q "Up"; then
    print_success "Celery worker is running"
else
    print_warning "Celery worker is not running"
    ((WARNINGS++))
fi

if docker-compose ps celery-beat | grep -q "Up"; then
    print_success "Celery beat scheduler is running"
else
    print_warning "Celery beat scheduler is not running"
    ((WARNINGS++))
fi

if docker-compose ps flower | grep -q "Up"; then
    print_success "Flower monitoring is running (http://localhost:5555)"
else
    print_warning "Flower monitoring is not running"
    ((WARNINGS++))
fi

# Check API Server
print_header "API Server"

print_info "Checking FastAPI server..."
if curl -s http://localhost:8000/health &> /dev/null; then
    print_success "API server is running (http://localhost:8000)"
    print_success "API docs available at http://localhost:8000/docs"
else
    print_warning "API server is not responding on port 8000"
    print_info "You may need to start it manually with: uvicorn app.main:app --reload"
    ((WARNINGS++))
fi

# Test Database Connection
print_header "Database Connection"

print_info "Testing database connection..."
if [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 -c "
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def test_db():
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async with engine.connect() as conn:
            await conn.execute('SELECT 1')
        await engine.dispose()
        print('✓ Database connection successful')
        return True
    except Exception as e:
        print(f'✗ Database connection failed: {e}')
        return False

exit(0 if asyncio.run(test_db()) else 1)
" 2>/dev/null

if [ $? -eq 0 ]; then
    print_success "Database connection test passed"
else
    print_error "Database connection test failed"
    ((ERRORS++))
fi

# Test Redis Connection
print_info "Testing Redis connection..."
python3 -c "
import redis
from app.core.config import settings

try:
    r = redis.from_url(settings.REDIS_URL)
    r.ping()
    print('✓ Redis connection successful')
except Exception as e:
    print(f'✗ Redis connection failed: {e}')
    exit(1)
" 2>/dev/null

if [ $? -eq 0 ]; then
    print_success "Redis connection test passed"
else
    print_error "Redis connection test failed"
    ((ERRORS++))
fi

# Test Elasticsearch Connection
print_info "Testing Elasticsearch connection..."
python3 -c "
from elasticsearch import Elasticsearch
from app.core.config import settings

try:
    es = Elasticsearch([settings.ELASTICSEARCH_URL])
    if es.ping():
        print('✓ Elasticsearch connection successful')
    else:
        print('✗ Elasticsearch ping failed')
        exit(1)
except Exception as e:
    print(f'✗ Elasticsearch connection failed: {e}')
    exit(1)
" 2>/dev/null

if [ $? -eq 0 ]; then
    print_success "Elasticsearch connection test passed"
else
    print_error "Elasticsearch connection test failed"
    ((ERRORS++))
fi

# Test API Endpoints
print_header "API Endpoints"

if curl -s http://localhost:8000/health &> /dev/null; then
    print_info "Testing health endpoint..."
    HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
    if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
        print_success "Health endpoint responding correctly"
    else
        print_warning "Health endpoint returned unexpected response"
        ((WARNINGS++))
    fi
    
    print_info "Testing API root endpoint..."
    if curl -s http://localhost:8000/ &> /dev/null; then
        print_success "API root endpoint responding"
    else
        print_warning "API root endpoint not responding"
        ((WARNINGS++))
    fi
else
    print_warning "API server not running - skipping endpoint tests"
fi

# Summary
print_header "Verification Summary"

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    print_success "All checks passed! Backend is fully operational."
    echo ""
    echo "Available services:"
    echo "  • API Server: http://localhost:8000"
    echo "  • API Docs: http://localhost:8000/docs"
    echo "  • Flower (Celery): http://localhost:5555"
    echo ""
    exit 0
elif [ $ERRORS -eq 0 ]; then
    print_warning "Verification completed with $WARNINGS warning(s)"
    echo ""
    echo "Core services are running, but some optional services may need attention."
    exit 0
else
    print_error "Verification failed with $ERRORS error(s) and $WARNINGS warning(s)"
    echo ""
    echo "Please check the errors above and ensure all required services are running."
    echo "Try running: ./start.sh"
    exit 1
fi