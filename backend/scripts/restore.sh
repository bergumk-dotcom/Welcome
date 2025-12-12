#!/bin/bash
# Database restore script
# Usage: ./scripts/restore.sh [backup_name]

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_DIR/backups"

if [ -z "$1" ]; then
    echo "Usage: ./scripts/restore.sh [backup_name]"
    echo ""
    echo "Available backups:"
    ls -lh "$BACKUP_DIR"/*.dump.gz 2>/dev/null | awk '{print $9}' | xargs -n 1 basename
    exit 1
fi

BACKUP_NAME=$1
BACKUP_FILE="$BACKUP_DIR/${BACKUP_NAME}.dump.gz"

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "========================================="
echo "Restoring backup: $BACKUP_NAME"
echo "========================================="

# Load environment variables
if [ -f "$PROJECT_DIR/.env" ]; then
    export $(cat "$PROJECT_DIR/.env" | grep -v '^#' | xargs)
fi

# Extract database connection details
DB_HOST=${DATABASE_HOST:-localhost}
DB_PORT=${DATABASE_PORT:-5432}
DB_NAME=${DATABASE_NAME:-fluffy_rabbit_hug}
DB_USER=${DATABASE_USER:-postgres}

# Confirm restore
read -p "This will overwrite the current database. Are you sure? (yes/no): " CONFIRM
if [ "$CONFIRM" != "yes" ]; then
    echo "Restore cancelled"
    exit 0
fi

# Create a safety backup of current database
echo "Creating safety backup of current database..."
SAFETY_BACKUP="safety_backup_$(date +%Y%m%d_%H%M%S)"
bash "$SCRIPT_DIR/backup.sh" "$SAFETY_BACKUP"

# Decompress backup if needed
TEMP_BACKUP="$BACKUP_DIR/${BACKUP_NAME}.dump"
if [ -f "$BACKUP_FILE" ]; then
    echo "Decompressing backup..."
    gunzip -c "$BACKUP_FILE" > "$TEMP_BACKUP"
fi

# Stop application
echo "Stopping application..."
docker-compose down || true

# Drop and recreate database
echo "Dropping and recreating database..."
PGPASSWORD=$DATABASE_PASSWORD psql \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USER" \
    -d postgres \
    -c "DROP DATABASE IF EXISTS $DB_NAME;"

PGPASSWORD=$DATABASE_PASSWORD psql \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USER" \
    -d postgres \
    -c "CREATE DATABASE $DB_NAME;"

# Restore database
echo "Restoring database..."
PGPASSWORD=$DATABASE_PASSWORD pg_restore \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USER" \
    -d "$DB_NAME" \
    -v \
    "$TEMP_BACKUP"

# Clean up temporary file
rm -f "$TEMP_BACKUP"

# Restore Redis data if available
REDIS_BACKUP="$BACKUP_DIR/${BACKUP_NAME}_redis.rdb"
if [ -f "$REDIS_BACKUP" ]; then
    echo "Restoring Redis data..."
    # Copy to Redis data directory (adjust path as needed)
    cp "$REDIS_BACKUP" /var/lib/redis/dump.rdb 2>/dev/null || echo "Redis restore skipped"
fi

# Start application
echo "Starting application..."
docker-compose up -d

# Wait for services
echo "Waiting for services to start..."
sleep 10

# Run health check
echo "Running health check..."
bash "$SCRIPT_DIR/health_check.sh"

echo "========================================="
echo "Restore completed successfully!"
echo "========================================="
echo "Restored from: $BACKUP_FILE"
echo "Safety backup created: $SAFETY_BACKUP"
echo ""
echo "If you need to rollback, run:"
echo "  ./scripts/restore.sh $SAFETY_BACKUP"