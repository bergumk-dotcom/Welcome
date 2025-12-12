#!/bin/bash
# Database backup script
# Usage: ./scripts/backup.sh [backup_name]

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_DIR/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME=${1:-"backup_$TIMESTAMP"}

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

echo "========================================="
echo "Creating backup: $BACKUP_NAME"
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

# Create PostgreSQL backup
echo "Backing up PostgreSQL database..."
PGPASSWORD=$DATABASE_PASSWORD pg_dump \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USER" \
    -d "$DB_NAME" \
    -F c \
    -f "$BACKUP_DIR/${BACKUP_NAME}.dump"

# Compress backup
echo "Compressing backup..."
gzip "$BACKUP_DIR/${BACKUP_NAME}.dump"

# Create metadata file
echo "Creating metadata..."
cat > "$BACKUP_DIR/${BACKUP_NAME}.meta" << EOF
Backup Name: $BACKUP_NAME
Timestamp: $TIMESTAMP
Database: $DB_NAME
Host: $DB_HOST
Port: $DB_PORT
User: $DB_USER
Size: $(du -h "$BACKUP_DIR/${BACKUP_NAME}.dump.gz" | cut -f1)
EOF

# Backup Redis data (if available)
if command -v redis-cli &> /dev/null; then
    echo "Backing up Redis data..."
    redis-cli --rdb "$BACKUP_DIR/${BACKUP_NAME}_redis.rdb" 2>/dev/null || echo "Redis backup skipped"
fi

# Backup Elasticsearch indices (if available)
if command -v curl &> /dev/null && [ ! -z "$ELASTICSEARCH_URL" ]; then
    echo "Backing up Elasticsearch indices..."
    curl -X PUT "$ELASTICSEARCH_URL/_snapshot/backup_repo/$BACKUP_NAME?wait_for_completion=true" 2>/dev/null || echo "Elasticsearch backup skipped"
fi

# Clean up old backups (keep last 7 days)
echo "Cleaning up old backups..."
find "$BACKUP_DIR" -name "backup_*.dump.gz" -mtime +7 -delete
find "$BACKUP_DIR" -name "backup_*.meta" -mtime +7 -delete

echo "========================================="
echo "Backup completed successfully!"
echo "========================================="
echo "Backup location: $BACKUP_DIR/${BACKUP_NAME}.dump.gz"
echo "Backup size: $(du -h "$BACKUP_DIR/${BACKUP_NAME}.dump.gz" | cut -f1)"
echo ""
echo "To restore this backup, run:"
echo "  ./scripts/restore.sh $BACKUP_NAME"