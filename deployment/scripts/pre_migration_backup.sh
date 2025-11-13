#!/bin/bash
#
# Pre-Migration Backup Script
# Creates a backup of the database before running migrations
#

set -e  # Exit on error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"
BACKUP_DIR="${BACKUP_DIR:-$HOME/backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/pre_migration_backup_$TIMESTAMP.sql"
LOG_FILE="$BACKUP_DIR/backup_$TIMESTAMP.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1" | tee -a "$LOG_FILE"
}

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

log "Starting pre-migration backup"
log "Backup file: $BACKUP_FILE"

# Load environment variables
if [ -f "$APP_DIR/.env" ]; then
    source "$APP_DIR/.env"
    log "Loaded environment variables"
else
    error ".env file not found at $APP_DIR/.env"
    exit 1
fi

# Determine database type and backup accordingly
if [[ $DATABASE_URL == postgresql://* ]] || [[ $DATABASE_URL == postgres://* ]]; then
    log "Detected PostgreSQL database"

    # Parse PostgreSQL connection string
    # Format: postgresql://user:password@host:port/database
    DB_USER=$(echo $DATABASE_URL | sed -n 's|.*://\([^:]*\):.*|\1|p')
    DB_PASS=$(echo $DATABASE_URL | sed -n 's|.*://[^:]*:\([^@]*\)@.*|\1|p')
    DB_HOST=$(echo $DATABASE_URL | sed -n 's|.*@\([^:/]*\).*|\1|p')
    DB_PORT=$(echo $DATABASE_URL | sed -n 's|.*:\([0-9]*\)/.*|\1|p')
    DB_NAME=$(echo $DATABASE_URL | sed -n 's|.*/\([^?]*\).*|\1|p')

    # Use default port if not specified
    DB_PORT=${DB_PORT:-5432}

    log "Database: $DB_NAME on $DB_HOST:$DB_PORT"

    # Create backup using pg_dump
    export PGPASSWORD="$DB_PASS"
    if pg_dump -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" "$DB_NAME" > "$BACKUP_FILE" 2>> "$LOG_FILE"; then
        log "PostgreSQL backup completed successfully"
    else
        error "PostgreSQL backup failed"
        exit 1
    fi
    unset PGPASSWORD

elif [[ $DATABASE_URL == sqlite://* ]] || [[ $DATABASE_URL == *".db" ]]; then
    log "Detected SQLite database"

    # Extract SQLite path
    SQLITE_PATH=$(echo $DATABASE_URL | sed 's|sqlite:///||')

    if [ ! -f "$SQLITE_PATH" ]; then
        error "SQLite database file not found: $SQLITE_PATH"
        exit 1
    fi

    log "Database file: $SQLITE_PATH"

    # Create backup by copying file
    if cp "$SQLITE_PATH" "$BACKUP_FILE" 2>> "$LOG_FILE"; then
        log "SQLite backup completed successfully"
    else
        error "SQLite backup failed"
        exit 1
    fi
else
    error "Unsupported database type: $DATABASE_URL"
    exit 1
fi

# Get backup file size
BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
log "Backup size: $BACKUP_SIZE"

# Get current database version (Flask-Migrate/Alembic)
cd "$APP_DIR"
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    DB_VERSION=$(flask db current 2>/dev/null || echo "unknown")
    log "Current database version: $DB_VERSION"
    deactivate
fi

# Create metadata file
METADATA_FILE="$BACKUP_DIR/pre_migration_backup_$TIMESTAMP.meta"
cat > "$METADATA_FILE" << EOF
Backup Timestamp: $TIMESTAMP
Backup File: $BACKUP_FILE
Backup Size: $BACKUP_SIZE
Database Type: $(echo $DATABASE_URL | cut -d: -f1)
Database Version: $DB_VERSION
Created By: $USER
Hostname: $(hostname)
Purpose: Pre-migration backup
EOF

log "Metadata saved to: $METADATA_FILE"

# Verify backup file is not empty
if [ ! -s "$BACKUP_FILE" ]; then
    error "Backup file is empty!"
    exit 1
fi

log "Backup verification passed"

# Output summary
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║             PRE-MIGRATION BACKUP COMPLETE                  ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "  Backup File:     $BACKUP_FILE"
echo "  Backup Size:     $BACKUP_SIZE"
echo "  Database Version: $DB_VERSION"
echo "  Log File:        $LOG_FILE"
echo ""
echo "To restore this backup:"
echo "  ./deployment/scripts/restore_backup.sh $BACKUP_FILE"
echo ""

exit 0
