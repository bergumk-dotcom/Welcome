#!/bin/bash
# Production deployment script
# Usage: ./scripts/deploy.sh [environment]

set -e  # Exit on error

ENVIRONMENT=${1:-production}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================="
echo "Deploying to: $ENVIRONMENT"
echo "========================================="

# Load environment variables
if [ -f "$PROJECT_DIR/.env.$ENVIRONMENT" ]; then
    echo "Loading environment variables from .env.$ENVIRONMENT"
    export $(cat "$PROJECT_DIR/.env.$ENVIRONMENT" | grep -v '^#' | xargs)
else
    echo "Warning: .env.$ENVIRONMENT not found"
fi

# Validate environment
echo "Validating environment..."
python3 -c "from app.core.production import EnvironmentValidator; EnvironmentValidator.validate_or_exit()"

# Create backup before deployment
echo "Creating backup..."
bash "$SCRIPT_DIR/backup.sh"

# Pull latest code (if using git)
if [ -d "$PROJECT_DIR/.git" ]; then
    echo "Pulling latest code..."
    git pull origin main
fi

# Build Docker images
echo "Building Docker images..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

# Stop old containers
echo "Stopping old containers..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

# Run database migrations
echo "Running database migrations..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml run --rm backend alembic upgrade head

# Start new containers
echo "Starting new containers..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 10

# Health check
echo "Running health check..."
MAX_RETRIES=30
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        echo "✓ Health check passed"
        break
    fi
    
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo "Health check attempt $RETRY_COUNT/$MAX_RETRIES..."
    sleep 2
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo "✗ Health check failed after $MAX_RETRIES attempts"
    echo "Rolling back..."
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml down
    bash "$SCRIPT_DIR/restore.sh"
    exit 1
fi

# Run smoke tests
echo "Running smoke tests..."
bash "$SCRIPT_DIR/health_check.sh"

# Clean up old Docker images
echo "Cleaning up old Docker images..."
docker image prune -f

echo "========================================="
echo "Deployment completed successfully!"
echo "========================================="
echo ""
echo "Services:"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Metrics: http://localhost:8000/metrics"
echo ""
echo "Logs:"
echo "  docker-compose logs -f backend"