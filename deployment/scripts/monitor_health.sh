#!/bin/bash
#
# Health Monitoring Script
# Checks application health and sends alerts if issues detected
#
# Usage:
#   ./monitor_health.sh
#

set -e

# Configuration
HEALTH_URL="${HEALTH_URL:-http://localhost:8000/health}"
ALERT_EMAIL="${ALERT_EMAIL:-}"
ALERT_THRESHOLD=3  # Number of failures before alerting
FAILURE_FILE="/tmp/health_check_failures"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[$(date '+%H:%M:%S')]${NC} $1"; }
error() { echo -e "${RED}[$(date '+%H:%M:%S')] ERROR:${NC} $1" >&2; }
warning() { echo -e "${YELLOW}[$(date '+%H:%M:%S')] WARNING:${NC} $1"; }

# Initialize failure counter
if [ ! -f "$FAILURE_FILE" ]; then
    echo "0" > "$FAILURE_FILE"
fi

FAILURES=$(cat "$FAILURE_FILE")

# Check health endpoint
check_health() {
    local response=$(curl -s -o /dev/null -w "%{http_code}" "$HEALTH_URL" 2>/dev/null || echo "000")

    if [ "$response" = "200" ]; then
        log "✓ Health check passed"
        echo "0" > "$FAILURE_FILE"
        return 0
    else
        error "✗ Health check failed (HTTP $response)"
        FAILURES=$((FAILURES + 1))
        echo "$FAILURES" > "$FAILURE_FILE"
        return 1
    fi
}

# Check database
check_database() {
    if systemctl is-active --quiet postgresql; then
        log "✓ PostgreSQL is running"
        return 0
    else
        error "✗ PostgreSQL is not running"
        return 1
    fi
}

# Check application service
check_app_service() {
    if systemctl is-active --quiet app.service; then
        log "✓ Application service is running"
        return 0
    else
        error "✗ Application service is not running"
        return 1
    fi
}

# Check Nginx
check_nginx() {
    if systemctl is-active --quiet nginx; then
        log "✓ Nginx is running"
        return 0
    else
        error "✗ Nginx is not running"
        return 1
    fi
}

# Check disk space
check_disk_space() {
    local usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')

    if [ "$usage" -lt 80 ]; then
        log "✓ Disk space OK ($usage%)"
        return 0
    elif [ "$usage" -lt 90 ]; then
        warning "⚠ Disk space warning ($usage%)"
        return 0
    else
        error "✗ Disk space critical ($usage%)"
        return 1
    fi
}

# Send alert
send_alert() {
    local subject="$1"
    local message="$2"

    if [ -n "$ALERT_EMAIL" ]; then
        echo "$message" | mail -s "$subject" "$ALERT_EMAIL"
        log "Alert sent to $ALERT_EMAIL"
    fi
}

# Main monitoring
main() {
    log "Starting health check..."

    local all_ok=true

    check_app_service || all_ok=false
    check_database || all_ok=false
    check_nginx || all_ok=false
    check_health || all_ok=false
    check_disk_space || all_ok=false

    if [ "$all_ok" = true ]; then
        log "✓ All checks passed"
        return 0
    else
        error "✗ Some checks failed (failures: $FAILURES)"

        if [ "$FAILURES" -ge "$ALERT_THRESHOLD" ]; then
            warning "Alert threshold reached ($FAILURES >= $ALERT_THRESHOLD)"

            ALERT_MSG="Application health check failures detected!

Failure count: $FAILURES
Time: $(date)
Server: $(hostname)

Failed checks:
$(check_app_service 2>&1 || true)
$(check_database 2>&1 || true)
$(check_nginx 2>&1 || true)
$(check_health 2>&1 || true)
$(check_disk_space 2>&1 || true)

Please investigate immediately.
"

            send_alert "⚠ Application Health Alert" "$ALERT_MSG"

            # Reset failure counter after sending alert
            echo "0" > "$FAILURE_FILE"
        fi

        return 1
    fi
}

main
exit $?
