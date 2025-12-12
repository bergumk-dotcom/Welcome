#!/bin/bash
# Health check script for production monitoring
# Usage: ./scripts/health_check.sh [host] [port]

HOST=${1:-localhost}
PORT=${2:-8000}
BASE_URL="http://$HOST:$PORT"

echo "========================================="
echo "Running health checks on $BASE_URL"
echo "========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track overall status
OVERALL_STATUS=0

# Function to check endpoint
check_endpoint() {
    local endpoint=$1
    local expected_status=${2:-200}
    local description=$3
    
    echo -n "Checking $description... "
    
    response=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL$endpoint" 2>/dev/null)
    
    if [ "$response" = "$expected_status" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $response)"
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $response, expected $expected_status)"
        OVERALL_STATUS=1
        return 1
    fi
}

# Function to check endpoint with JSON response
check_json_endpoint() {
    local endpoint=$1
    local description=$2
    
    echo -n "Checking $description... "
    
    response=$(curl -s "$BASE_URL$endpoint" 2>/dev/null)
    status=$(echo "$response" | jq -r '.status' 2>/dev/null)
    
    if [ "$status" = "healthy" ] || [ "$status" = "alive" ] || [ "$status" = "ready" ]; then
        echo -e "${GREEN}✓ PASS${NC} (status: $status)"
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (status: $status)"
        echo "Response: $response"
        OVERALL_STATUS=1
        return 1
    fi
}

echo ""
echo "Basic Health Checks:"
echo "-------------------"

# Basic health check
check_json_endpoint "/health" "Basic health"

# Liveness probe
check_json_endpoint "/health/live" "Liveness probe"

# Readiness probe
check_json_endpoint "/health/ready" "Readiness probe"

echo ""
echo "API Endpoints:"
echo "-------------"

# API documentation
check_endpoint "/docs" 200 "API documentation"

# OpenAPI schema
check_endpoint "/openapi.json" 200 "OpenAPI schema"

echo ""
echo "Service Dependencies:"
echo "--------------------"

# Check if we can get detailed health (requires auth, so we just check if endpoint exists)
response=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/health/dependencies" 2>/dev/null)
if [ "$response" = "401" ] || [ "$response" = "200" ]; then
    echo -e "Dependencies endpoint: ${GREEN}✓ AVAILABLE${NC}"
else
    echo -e "Dependencies endpoint: ${YELLOW}⚠ WARNING${NC} (HTTP $response)"
fi

echo ""
echo "Performance Checks:"
echo "------------------"

# Measure response time
echo -n "Response time: "
start_time=$(date +%s%N)
curl -s "$BASE_URL/health" > /dev/null 2>&1
end_time=$(date +%s%N)
duration=$(( (end_time - start_time) / 1000000 ))

if [ $duration -lt 100 ]; then
    echo -e "${GREEN}${duration}ms (excellent)${NC}"
elif [ $duration -lt 500 ]; then
    echo -e "${GREEN}${duration}ms (good)${NC}"
elif [ $duration -lt 1000 ]; then
    echo -e "${YELLOW}${duration}ms (acceptable)${NC}"
else
    echo -e "${RED}${duration}ms (slow)${NC}"
    OVERALL_STATUS=1
fi

# Check if metrics endpoint is accessible (internal only)
if [ "$HOST" = "localhost" ] || [ "$HOST" = "127.0.0.1" ]; then
    echo -n "Metrics endpoint: "
    response=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/metrics" 2>/dev/null)
    if [ "$response" = "200" ]; then
        echo -e "${GREEN}✓ AVAILABLE${NC}"
    else
        echo -e "${YELLOW}⚠ NOT AVAILABLE${NC} (HTTP $response)"
    fi
fi

echo ""
echo "========================================="

if [ $OVERALL_STATUS -eq 0 ]; then
    echo -e "${GREEN}All health checks passed!${NC}"
    exit 0
else
    echo -e "${RED}Some health checks failed!${NC}"
    exit 1
fi