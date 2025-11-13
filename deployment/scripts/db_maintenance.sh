#!/bin/bash
#
# Database Maintenance Script
# Performs routine PostgreSQL maintenance tasks
#
# Usage:
#   ./db_maintenance.sh
#

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"
LOG_FILE="/home/appuser/app/logs/db_maintenance_$(date +%Y%m%d_%H%M%S).log"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

info() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

# Load environment
if [ -f "$APP_DIR/.env" ]; then
    source "$APP_DIR/.env"
fi

# Parse database connection
DB_USER=$(echo $DATABASE_URL | sed -n 's|.*://\([^:]*\):.*|\1|p')
DB_PASS=$(echo $DATABASE_URL | sed -n 's|.*://[^:]*:\([^@]*\)@.*|\1|p')
DB_HOST=$(echo $DATABASE_URL | sed -n 's|.*@\([^:/]*\).*|\1|p')
DB_PORT=$(echo $DATABASE_URL | sed -n 's|.*:\([0-9]*\)/.*|\1|p')
DB_NAME=$(echo $DATABASE_URL | sed -n 's|.*/\([^?]*\).*|\1|p')
DB_PORT=${DB_PORT:-5432}

export PGPASSWORD="$DB_PASS"

log "=" | tr '=' '-' | head -c 60
log "Database Maintenance - $DB_NAME"
log "=" | tr '=' '-' | head -c 60

# Get database size before
DB_SIZE_BEFORE=$(psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -t -c "SELECT pg_size_pretty(pg_database_size('$DB_NAME'));" | xargs)
info "Database size before: $DB_SIZE_BEFORE"

# Vacuum analyze
log "Running VACUUM ANALYZE..."
START_TIME=$(date +%s)

psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" << EOF
VACUUM ANALYZE VERBOSE;
EOF

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
log "✓ VACUUM ANALYZE completed in ${DURATION}s"

# Reindex if needed
log "Checking for bloated indexes..."
BLOATED_INDEXES=$(psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -t -c "
SELECT count(*)
FROM pg_stat_user_indexes
WHERE idx_scan = 0 AND indexrelname NOT LIKE 'pg_%';
" | xargs)

if [ "$BLOATED_INDEXES" -gt 0 ]; then
    log "Found $BLOATED_INDEXES unused indexes"
    info "Consider reviewing unused indexes"
fi

# Update statistics
log "Updating statistics..."
psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" << EOF
ANALYZE;
EOF
log "✓ Statistics updated"

# Get database size after
DB_SIZE_AFTER=$(psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -t -c "SELECT pg_size_pretty(pg_database_size('$DB_NAME'));" | xargs)
info "Database size after: $DB_SIZE_AFTER"

# Table statistics
log "Generating table statistics..."
psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" << EOF
SELECT
    relname as table_name,
    n_tup_ins as inserts,
    n_tup_upd as updates,
    n_tup_del as deletes,
    n_live_tup as live_tuples,
    n_dead_tup as dead_tuples
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC;
EOF

# Check for long-running queries
log "Checking for long-running queries..."
LONG_QUERIES=$(psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -t -c "
SELECT count(*)
FROM pg_stat_activity
WHERE state = 'active'
  AND now() - query_start > interval '5 minutes';
" | xargs)

if [ "$LONG_QUERIES" -gt 0 ]; then
    log "⚠ Found $LONG_QUERIES long-running queries"
fi

# Check connection count
CONNECTIONS=$(psql -U "$DB_USER" -h "$DB_HOST" -p "$DB_PORT" -d "$DB_NAME" -t -c "
SELECT count(*) FROM pg_stat_activity WHERE datname = '$DB_NAME';
" | xargs)
info "Current connections: $CONNECTIONS"

unset PGPASSWORD

log "=" | tr '=' '-' | head -c 60
log "Database Maintenance Complete"
log "Duration: ${DURATION}s"
log "Log file: $LOG_FILE"
log "=" | tr '=' '-' | head -c 60

exit 0
