#!/bin/bash
#
# Automated Backup Script
# Backs up PostgreSQL database and optionally file uploads
#
# Usage:
#   ./backup.sh              # Database only
#   ./backup.sh --full       # Database + files
#   ./backup.sh --uploads    # Files only
#

set -e  # Exit on error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"
BACKUP_DIR="${BACKUP_DIR:-$HOME/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DATE_DIR=$(date +%Y%m%d)
UPLOAD_DIR="/home/appuser/app/uploads"
COMPRESS=true
OFFSITE_SYNC=false
S3_BUCKET="${S3_BUCKET:-}"

# Parse arguments
BACKUP_TYPE="database"
while [[ $# -gt 0 ]]; do
    case $1 in
        --full)
            BACKUP_TYPE="full"
            shift
            ;;
        --uploads)
            BACKUP_TYPE="uploads"
            shift
            ;;
        --verbose)
            set -x
            shift
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--full] [--uploads] [--verbose]"
            exit 1
            ;;
    esac
done

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1" >&2
}

warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

info() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')] INFO:${NC} $1"
}

# Create backup directories
mkdir -p "$BACKUP_DIR/$DATE_DIR"
mkdir -p "$BACKUP_DIR/logs"
LOG_FILE="$BACKUP_DIR/logs/backup_$TIMESTAMP.log"

# Redirect output to log file
exec 1> >(tee -a "$LOG_FILE")
exec 2>&1

log "=" | tr '=' '-' | head -c 60
log "Starting Backup - Type: $BACKUP_TYPE"
log "=" | tr '=' '-' | head -c 60

# Load environment variables
if [ -f "$APP_DIR/.env" ]; then
    source "$APP_DIR/.env"
    info "Loaded environment variables"
else
    warning ".env file not found, using environment variables"
fi

# Backup database
backup_database() {
    log "Backing up database..."

    if [[ -z "$DATABASE_URL" ]]; then
        error "DATABASE_URL not set"
        return 1
    fi

    # Parse PostgreSQL connection string
    DB_USER=$(echo $DATABASE_URL | sed -n 's|.*://\([^:]*\):.*|\1|p')
    DB_PASS=$(echo $DATABASE_URL | sed -n 's|.*://[^:]*:\([^@]*\)@.*|\1|p')
    DB_HOST=$(echo $DATABASE_URL | sed -n 's|.*@\([^:/]*\).*|\1|p')
    DB_PORT=$(echo $DATABASE_URL | sed -n 's|.*:\([0-9]*\)/.*|\1|p')
    DB_NAME=$(echo $DATABASE_URL | sed -n 's|.*/\([^?]*\).*|\1|p')

    DB_PORT=${DB_PORT:-5432}

    BACKUP_FILE="$BACKUP_DIR/$DATE_DIR/database_$TIMESTAMP.sql"

    info "Database: $DB_NAME on $DB_HOST:$DB_PORT"

    # Create backup
    export PGPASSWORD="$DB_PASS"
    if pg_dump -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" "$DB_NAME" > "$BACKUP_FILE"; then
        log "✓ Database backup created: $(basename "$BACKUP_FILE")"
    else
        error "Database backup failed"
        return 1
    fi
    unset PGPASSWORD

    # Compress backup
    if [ "$COMPRESS" = true ]; then
        info "Compressing backup..."
        if gzip "$BACKUP_FILE"; then
            BACKUP_FILE="${BACKUP_FILE}.gz"
            log "✓ Backup compressed: $(basename "$BACKUP_FILE")"
        else
            warning "Compression failed, keeping uncompressed backup"
        fi
    fi

    # Get file size
    BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    info "Backup size: $BACKUP_SIZE"

    # Verify backup
    if [ ! -s "$BACKUP_FILE" ]; then
        error "Backup file is empty!"
        return 1
    fi

    log "✓ Database backup completed successfully"
    return 0
}

# Backup uploads
backup_uploads() {
    log "Backing up uploads directory..."

    if [ ! -d "$UPLOAD_DIR" ]; then
        warning "Upload directory not found: $UPLOAD_DIR"
        return 1
    fi

    UPLOAD_COUNT=$(find "$UPLOAD_DIR" -type f | wc -l)
    info "Files to backup: $UPLOAD_COUNT"

    BACKUP_FILE="$BACKUP_DIR/$DATE_DIR/uploads_$TIMESTAMP.tar.gz"

    if tar -czf "$BACKUP_FILE" -C "$(dirname "$UPLOAD_DIR")" "$(basename "$UPLOAD_DIR")"; then
        BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        log "✓ Uploads backup created: $(basename "$BACKUP_FILE") ($BACKUP_SIZE)"
        return 0
    else
        error "Uploads backup failed"
        return 1
    fi
}

# Backup configuration files
backup_config() {
    log "Backing up configuration files..."

    CONFIG_FILES=(
        "$APP_DIR/.env"
        "/etc/nginx/sites-available/app"
        "$APP_DIR/gunicorn_config.py"
    )

    BACKUP_FILE="$BACKUP_DIR/$DATE_DIR/config_$TIMESTAMP.tar.gz"

    # Create temporary directory for config files
    TMP_DIR=$(mktemp -d)
    mkdir -p "$TMP_DIR/config"

    for file in "${CONFIG_FILES[@]}"; do
        if [ -f "$file" ]; then
            cp "$file" "$TMP_DIR/config/" 2>/dev/null || true
        fi
    done

    if tar -czf "$BACKUP_FILE" -C "$TMP_DIR" config; then
        log "✓ Configuration backup created"
    else
        warning "Configuration backup failed"
    fi

    rm -rf "$TMP_DIR"
}

# Clean old backups
cleanup_old_backups() {
    log "Cleaning up old backups (retention: $RETENTION_DAYS days)..."

    DELETED=0
    while IFS= read -r dir; do
        if [ -d "$dir" ] && [ "$dir" != "$BACKUP_DIR/$DATE_DIR" ]; then
            rm -rf "$dir"
            ((DELETED++))
            info "Deleted: $(basename "$dir")"
        fi
    done < <(find "$BACKUP_DIR" -maxdepth 1 -type d -mtime +$RETENTION_DAYS)

    if [ $DELETED -gt 0 ]; then
        log "✓ Deleted $DELETED old backup directories"
    else
        info "No old backups to delete"
    fi
}

# Sync to offsite location
offsite_sync() {
    if [ "$OFFSITE_SYNC" != true ]; then
        return 0
    fi

    log "Syncing to offsite location..."

    if [ -n "$S3_BUCKET" ]; then
        info "Syncing to S3: $S3_BUCKET"
        if aws s3 sync "$BACKUP_DIR/$DATE_DIR/" "$S3_BUCKET/$DATE_DIR/" \
            --storage-class STANDARD_IA \
            --no-progress; then
            log "✓ Offsite sync completed"
        else
            error "Offsite sync failed"
            return 1
        fi
    else
        warning "S3_BUCKET not configured, skipping offsite sync"
    fi
}

# Main backup execution
main() {
    START_TIME=$(date +%s)

    case "$BACKUP_TYPE" in
        database)
            backup_database || exit 1
            ;;
        uploads)
            backup_uploads || exit 1
            ;;
        full)
            backup_database || exit 1
            backup_uploads || exit 1
            backup_config || true
            ;;
        *)
            error "Unknown backup type: $BACKUP_TYPE"
            exit 1
            ;;
    esac

    # Cleanup old backups
    cleanup_old_backups

    # Offsite sync
    offsite_sync || true

    # Calculate duration
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))

    # Create backup summary
    SUMMARY_FILE="$BACKUP_DIR/$DATE_DIR/backup_summary_$TIMESTAMP.txt"
    cat > "$SUMMARY_FILE" << EOF
Backup Summary
==============
Timestamp: $TIMESTAMP
Type: $BACKUP_TYPE
Duration: ${DURATION}s
Status: SUCCESS

Files Created:
$(ls -lh "$BACKUP_DIR/$DATE_DIR/" | grep -v "^total" | grep -v "summary")

Backup Location: $BACKUP_DIR/$DATE_DIR/
Log File: $LOG_FILE
EOF

    log "=" | tr '=' '-' | head -c 60
    log "Backup Completed Successfully"
    log "Duration: ${DURATION}s"
    log "Location: $BACKUP_DIR/$DATE_DIR/"
    log "=" | tr '=' '-' | head -c 60

    # Display summary
    echo ""
    cat "$SUMMARY_FILE"

    return 0
}

# Run main function
main
EXIT_CODE=$?

# Send email notification (if configured)
if [ -n "$BACKUP_NOTIFICATION_EMAIL" ]; then
    if [ $EXIT_CODE -eq 0 ]; then
        SUBJECT="✓ Backup Success - $(date '+%Y-%m-%d')"
        tail -20 "$LOG_FILE" | mail -s "$SUBJECT" "$BACKUP_NOTIFICATION_EMAIL"
    else
        SUBJECT="✗ Backup Failed - $(date '+%Y-%m-%d')"
        tail -50 "$LOG_FILE" | mail -s "$SUBJECT" "$BACKUP_NOTIFICATION_EMAIL"
    fi
fi

exit $EXIT_CODE
