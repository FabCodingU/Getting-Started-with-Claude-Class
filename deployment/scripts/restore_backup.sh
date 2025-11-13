#!/bin/bash
#
# Database Restore Script
# Restores PostgreSQL database from backup
#
# Usage:
#   ./restore_backup.sh backup.sql.gz
#   ./restore_backup.sh --dry-run backup.sql.gz
#

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Functions
log() { echo -e "${GREEN}[$(date '+%H:%M:%S')]${NC} $1"; }
error() { echo -e "${RED}[$(date '+%H:%M:%S')] ERROR:${NC} $1" >&2; }
warning() { echo -e "${YELLOW}[$(date '+%H:%M:%S')] WARNING:${NC} $1"; }
info() { echo -e "${BLUE}[$(date '+%H:%M:%S')] INFO:${NC} $1"; }

# Parse arguments
DRY_RUN=false
BACKUP_FILE=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        *)
            BACKUP_FILE="$1"
            shift
            ;;
    esac
done

if [ -z "$BACKUP_FILE" ]; then
    error "Usage: $0 [--dry-run] <backup-file>"
    exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
    error "Backup file not found: $BACKUP_FILE"
    exit 1
fi

log "=" | tr '=' '-' | head -c 60
log "Database Restore Script"
if [ "$DRY_RUN" = true ]; then
    warning "DRY RUN MODE - No changes will be made"
fi
log "=" | tr '=' '-' | head -c 60

# Load environment
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"

if [ -f "$APP_DIR/.env" ]; then
    source "$APP_DIR/.env"
    info "Loaded environment variables"
fi

# Parse database connection
DB_USER=$(echo $DATABASE_URL | sed -n 's|.*://\([^:]*\):.*|\1|p')
DB_PASS=$(echo $DATABASE_URL | sed -n 's|.*://[^:]*:\([^@]*\)@.*|\1|p')
DB_HOST=$(echo $DATABASE_URL | sed -n 's|.*@\([^:/]*\).*|\1|p')
DB_PORT=$(echo $DATABASE_URL | sed -n 's|.*:\([0-9]*\)/.*|\1|p')
DB_NAME=$(echo $DATABASE_URL | sed -n 's|.*/\([^?]*\).*|\1|p')
DB_PORT=${DB_PORT:-5432}

info "Database: $DB_NAME on $DB_HOST:$DB_PORT"
info "Backup file: $BACKUP_FILE"

# Check backup file
BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
info "Backup size: $BACKUP_SIZE"

# Verify backup file integrity
log "Verifying backup file..."
if [[ "$BACKUP_FILE" == *.gz ]]; then
    if ! gunzip -t "$BACKUP_FILE" 2>/dev/null; then
        error "Backup file is corrupted (gzip test failed)"
        exit 1
    fi
    info "✓ Backup file integrity verified (compressed)"
else
    info "✓ Backup file is uncompressed"
fi

if [ "$DRY_RUN" = true ]; then
    log "✓ Dry run verification complete"
    echo ""
    echo "To perform actual restore, run:"
    echo "  $0 $BACKUP_FILE"
    echo ""
    echo "⚠️  WARNING: This will overwrite all data in database '$DB_NAME'"
    exit 0
fi

# Confirmation prompt
echo ""
warning "⚠️  WARNING: This will OVERWRITE all data in database '$DB_NAME'"
echo ""
echo "Current database statistics:"
export PGPASSWORD="$DB_PASS"
psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -c "
SELECT 'users' as table_name, COUNT(*) FROM users
UNION ALL
SELECT 'territories', COUNT(*) FROM territories
UNION ALL
SELECT 'assignments', COUNT(*) FROM assignments;" 2>/dev/null || true
echo ""

read -p "Are you sure you want to continue? Type 'yes' to confirm: " CONFIRM
if [ "$CONFIRM" != "yes" ]; then
    error "Restore cancelled by user"
    exit 1
fi

# Create safety backup
log "Creating safety backup..."
SAFETY_BACKUP="/tmp/safety_backup_$(date +%Y%m%d_%H%M%S).sql"
pg_dump -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" "$DB_NAME" > "$SAFETY_BACKUP"
log "✓ Safety backup created: $SAFETY_BACKUP"

# Stop application
log "Stopping application..."
if sudo systemctl is-active --quiet app.service; then
    sudo systemctl stop app.service
    log "✓ Application stopped"
    APP_WAS_RUNNING=true
else
    info "Application was not running"
    APP_WAS_RUNNING=false
fi

# Drop and recreate database
log "Recreating database..."
sudo -u postgres psql << EOF
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = '$DB_NAME' AND pid <> pg_backend_pid();

DROP DATABASE IF EXISTS $DB_NAME;
CREATE DATABASE $DB_NAME;
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
EOF

log "✓ Database recreated"

# Restore from backup
log "Restoring from backup..."
START_TIME=$(date +%s)

if [[ "$BACKUP_FILE" == *.gz ]]; then
    gunzip -c "$BACKUP_FILE" | psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME"
else
    psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" < "$BACKUP_FILE"
fi

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

log "✓ Restore completed in ${DURATION}s"

# Verify restoration
log "Verifying restoration..."
echo ""
echo "Restored database statistics:"
psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -c "
SELECT 'users' as table_name, COUNT(*) FROM users
UNION ALL
SELECT 'territories', COUNT(*) FROM territories
UNION ALL
SELECT 'assignments', COUNT(*) FROM assignments;"
echo ""

# Start application
if [ "$APP_WAS_RUNNING" = true ]; then
    log "Starting application..."
    sudo systemctl start app.service
    sleep 2
    if sudo systemctl is-active --quiet app.service; then
        log "✓ Application started successfully"
    else
        error "Application failed to start"
        warning "Check logs: sudo journalctl -u app.service -n 50"
        exit 1
    fi
fi

# Test application
log "Testing application..."
if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
    log "✓ Application health check passed"
else
    warning "Application health check failed"
fi

unset PGPASSWORD

# Summary
log "=" | tr '=' '-' | head -c 60
log "Restore Completed Successfully"
log "=" | tr '=' '-' | head -c 60
echo ""
echo "  Backup file:    $BACKUP_FILE"
echo "  Database:       $DB_NAME"
echo "  Duration:       ${DURATION}s"
echo "  Safety backup:  $SAFETY_BACKUP"
echo ""
echo "Next steps:"
echo "  1. Verify application is working correctly"
echo "  2. Test critical functionality"
echo "  3. Delete safety backup if no longer needed:"
echo "     rm $SAFETY_BACKUP"
echo ""

exit 0
