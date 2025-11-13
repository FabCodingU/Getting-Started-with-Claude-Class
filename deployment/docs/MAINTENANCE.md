# Maintenance and Updates Guide

Guide for maintaining and updating your Flask application in production.

## Table of Contents

- [Regular Maintenance Tasks](#regular-maintenance-tasks)
- [Updating Dependencies](#updating-dependencies)
- [Security Patches](#security-patches)
- [Database Maintenance](#database-maintenance)
- [Log Management](#log-management)
- [Performance Optimization](#performance-optimization)
- [Troubleshooting](#troubleshooting)

## Regular Maintenance Tasks

### Daily Tasks (Automated)

- [x] Automated backups (1 AM)
- [x] Log rotation
- [x] Health checks (every 5 min)
- [x] Disk space monitoring
- [x] Daily summary email

### Weekly Tasks

- [ ] Review error logs
- [ ] Check backup integrity
- [ ] Review system resource usage
- [ ] Update security patches
- [ ] Review user activity

### Monthly Tasks

- [ ] Update dependencies
- [ ] Database optimization
- [ ] Certificate renewal check
- [ ] Review and archive old logs
- [ ] Performance review
- [ ] Security audit

### Quarterly Tasks

- [ ] Full security audit
- [ ] Disaster recovery test
- [ ] Update documentation
- [ ] Review backup strategy
- [ ] Capacity planning

## Updating Dependencies

### Check for Updates

```bash
cd /home/appuser/app
source venv/bin/activate

# List outdated packages
pip list --outdated

# Check specific package
pip show package-name
```

### Update Python Packages

```bash
# Create backup first
./deployment/scripts/backup.sh

# Update specific package
pip install --upgrade package-name

# Update all packages (use with caution)
pip install --upgrade -r requirements.txt

# Update requirements.txt
pip freeze > requirements.txt
```

### Safe Update Procedure

1. **Test in Development**
   ```bash
   # On development machine
   git checkout -b update-dependencies
   pip install --upgrade package-name
   pip freeze > requirements.txt

   # Run tests
   pytest
   python -m app

   # Commit changes
   git commit -am "Update dependencies"
   git push
   ```

2. **Test in Staging**
   ```bash
   # On staging server
   git pull origin update-dependencies
   pip install -r requirements.txt
   flask db upgrade
   sudo systemctl restart app.service

   # Run smoke tests
   curl https://staging.yourdomain.com/health
   ```

3. **Deploy to Production**
   ```bash
   # On production
   ./deployment/scripts/backup.sh
   git pull origin main
   pip install -r requirements.txt
   flask db upgrade
   sudo systemctl restart app.service

   # Verify
   curl https://yourdomain.com/health
   ```

### Update Command Script

Use the provided update script:

```bash
./deployment/scripts/update_app.sh
```

This script:
- Creates backup
- Pulls latest code
- Updates dependencies
- Runs migrations
- Restarts services
- Verifies health

## Security Patches

### System Updates

```bash
# Update system packages
sudo apt update
sudo apt upgrade -y

# Security updates only
sudo apt upgrade -y --security

# Check for reboot requirement
[ -f /var/run/reboot-required ] && echo "Reboot required"
```

### Automated Security Updates

```bash
# Install unattended-upgrades
sudo apt install unattended-upgrades

# Configure
sudo dpkg-reconfigure -plow unattended-upgrades

# Test configuration
sudo unattended-upgrades --dry-run --debug
```

Configure in `/etc/apt/apt.conf.d/50unattended-upgrades`:

```
Unattended-Upgrade::Allowed-Origins {
    "${distro_id}:${distro_codename}-security";
};
Unattended-Upgrade::Automatic-Reboot "false";
Unattended-Upgrade::Mail "admin@yourdomain.com";
```

### Python Security Updates

```bash
# Check for security vulnerabilities
pip install safety
safety check

# Check specific requirements file
safety check -r requirements.txt

# Update insecure packages
safety check --output json | jq -r '.[].package' | xargs pip install --upgrade
```

### SSL Certificate Renewal

```bash
# Check certificate expiration
sudo certbot certificates

# Test renewal
sudo certbot renew --dry-run

# Force renewal
sudo certbot renew

# Auto-renewal is enabled by default
sudo systemctl status certbot.timer
```

## Database Maintenance

### Vacuum and Analyze

```bash
# Manual vacuum
psql -U appuser -d app_production -c "VACUUM VERBOSE;"

# Vacuum analyze
psql -U appuser -d app_production -c "VACUUM ANALYZE;"

# Full vacuum (requires downtime)
sudo systemctl stop app.service
psql -U appuser -d app_production -c "VACUUM FULL VERBOSE;"
sudo systemctl start app.service
```

### Reindex

```bash
# Reindex specific table
psql -U appuser -d app_production -c "REINDEX TABLE users;"

# Reindex entire database
psql -U appuser -d app_production -c "REINDEX DATABASE app_production;"
```

### Database Statistics

```bash
# Table sizes
psql -U appuser -d app_production -c "
SELECT
    relname as table_name,
    pg_size_pretty(pg_total_relation_size(relid)) AS total_size,
    pg_size_pretty(pg_relation_size(relid)) AS table_size,
    pg_size_pretty(pg_total_relation_size(relid) - pg_relation_size(relid)) AS index_size
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_total_relation_size(relid) DESC;
"

# Database size
psql -U appuser -d app_production -c "
SELECT pg_size_pretty(pg_database_size('app_production'));
"

# Index usage
psql -U appuser -d app_production -c "
SELECT
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
"
```

### Automated Database Maintenance

```bash
./deployment/scripts/db_maintenance.sh
```

Add to cron:
```bash
# Weekly database maintenance (Sunday 3 AM)
0 3 * * 0 /home/appuser/app/deployment/scripts/db_maintenance.sh >> /home/appuser/app/logs/db_maintenance.log 2>&1
```

## Log Management

### Log Rotation Configuration

Create `/etc/logrotate.d/app`:

```
/home/appuser/app/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 appuser appuser
    sharedscripts
    postrotate
        systemctl reload app.service > /dev/null 2>&1 || true
    endscript
}
```

Test configuration:
```bash
sudo logrotate -d /etc/logrotate.d/app
sudo logrotate -f /etc/logrotate.d/app
```

### Manual Log Cleanup

```bash
# Remove logs older than 30 days
find /home/appuser/app/logs -name "*.log" -mtime +30 -delete

# Compress old logs
find /home/appuser/app/logs -name "*.log" -mtime +7 -exec gzip {} \;

# Clear specific log
> /home/appuser/app/logs/app.log
```

### Archive Old Logs

```bash
# Archive logs older than 90 days
./deployment/scripts/archive_logs.sh --older-than 90
```

## Performance Optimization

### Analyze Slow Queries

Enable slow query logging in PostgreSQL:

```bash
sudo nano /etc/postgresql/14/main/postgresql.conf
```

Add:
```
log_min_duration_statement = 1000  # Log queries slower than 1s
log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d '
```

Restart PostgreSQL:
```bash
sudo systemctl restart postgresql
```

View slow queries:
```bash
sudo grep "duration" /var/log/postgresql/postgresql-14-main.log | sort -t: -k2 -rn | head -10
```

### Optimize Database Queries

```bash
# Analyze query performance
psql -U appuser -d app_production

# Explain query
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'test@example.com';

# Find missing indexes
SELECT
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats
WHERE schemaname = 'public'
ORDER BY abs(correlation) DESC;
```

### Application Performance

```bash
# Check worker count
ps aux | grep gunicorn | wc -l

# Adjust workers in gunicorn_config.py
nano /home/appuser/app/gunicorn_config.py

# Restart
sudo systemctl restart app.service
```

### Cache Configuration

Implement caching:

```python
from flask_caching import Cache

cache = Cache(app, config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': 'redis://localhost:6379/0'
})

@app.route('/expensive-operation')
@cache.cached(timeout=300)
def expensive_operation():
    # Expensive operation
    return result
```

## Troubleshooting

### Application Not Starting

```bash
# Check service status
sudo systemctl status app.service

# View logs
sudo journalctl -u app.service -n 50

# Check configuration
cd /home/appuser/app
source venv/bin/activate
python -c "from app import create_app; app = create_app()"

# Test Gunicorn
gunicorn -c gunicorn_config.py --check-config app:app
```

### High CPU Usage

```bash
# Identify process
top -c

# Check Gunicorn workers
ps aux | grep gunicorn

# Check for infinite loops in logs
tail -f /home/appuser/app/logs/app.log

# Restart service
sudo systemctl restart app.service
```

### High Memory Usage

```bash
# Check memory
free -h

# Check process memory
ps aux | grep gunicorn | awk '{sum+=$6} END {print sum/1024 " MB"}'

# Reduce workers if needed
nano /home/appuser/app/gunicorn_config.py
```

### Database Connection Issues

```bash
# Test database connection
psql -U appuser -d app_production -h localhost

# Check connections
psql -U appuser -d app_production -c "
SELECT count(*) FROM pg_stat_activity WHERE datname = 'app_production';
"

# Check max connections
psql -U appuser -d app_production -c "SHOW max_connections;"

# Kill idle connections
psql -U postgres -c "
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'app_production'
  AND state = 'idle'
  AND state_change < current_timestamp - INTERVAL '1 hour';
"
```

### Disk Space Issues

```bash
# Check disk usage
df -h

# Find large files
du -sh /home/appuser/* | sort -h | tail -10

# Clean old backups
./deployment/scripts/cleanup_old_backups.sh --older-than 30

# Clean old logs
find /home/appuser/app/logs -name "*.log.gz" -mtime +30 -delete

# Clean uploads (if safe)
find /home/appuser/app/uploads -mtime +90 -type f
```

### SSL Certificate Issues

```bash
# Check certificate
sudo certbot certificates

# Check certificate expiration
openssl x509 -in /etc/letsencrypt/live/yourdomain.com/cert.pem -text -noout | grep "Not After"

# Renew certificate
sudo certbot renew

# Test SSL configuration
curl -vI https://yourdomain.com
```

## Maintenance Scripts

### Run All Maintenance Tasks

```bash
./deployment/scripts/maintenance_all.sh
```

This runs:
- Database vacuum and analyze
- Log rotation
- Backup cleanup
- System updates check
- Health check
- Performance report

### Schedule Maintenance

```bash
crontab -e
```

Add:
```bash
# Database maintenance (Sunday 3 AM)
0 3 * * 0 /home/appuser/app/deployment/scripts/db_maintenance.sh

# Log cleanup (Daily 2 AM)
0 2 * * * find /home/appuser/app/logs -name "*.log" -mtime +30 -delete

# Backup cleanup (Daily 4 AM)
0 4 * * * /home/appuser/app/deployment/scripts/cleanup_old_backups.sh --older-than 30

# System update check (Daily 5 AM)
0 5 * * * /home/appuser/app/deployment/scripts/check_updates.sh
```

## Emergency Procedures

### Restart All Services

```bash
./deployment/scripts/restart_all.sh
```

### Emergency Rollback

```bash
# Rollback to previous version
cd /home/appuser/app
git log --oneline -10  # Find previous commit
git checkout <previous-commit>
pip install -r requirements.txt
flask db downgrade -1
sudo systemctl restart app.service
```

### Emergency Database Restore

```bash
# Find latest backup
ls -lh /home/appuser/backups/

# Restore
./deployment/scripts/restore_backup.sh /home/appuser/backups/latest.sql.gz
```

## Maintenance Checklist

### Before Maintenance

- [ ] Notify users of planned maintenance
- [ ] Create full backup
- [ ] Document current state
- [ ] Prepare rollback plan
- [ ] Test in staging environment

### During Maintenance

- [ ] Enable maintenance mode (optional)
- [ ] Stop application
- [ ] Perform maintenance tasks
- [ ] Run verification tests
- [ ] Check logs for errors

### After Maintenance

- [ ] Start application
- [ ] Verify health checks
- [ ] Monitor for issues
- [ ] Notify users maintenance complete
- [ ] Document changes made

## Quick Reference

```bash
# Update application
./deployment/scripts/update_app.sh

# Database maintenance
./deployment/scripts/db_maintenance.sh

# Security updates
sudo apt update && sudo apt upgrade -y

# Check for vulnerabilities
safety check -r requirements.txt

# Renew SSL certificate
sudo certbot renew

# Clean old backups
./deployment/scripts/cleanup_old_backups.sh --older-than 30

# Full maintenance
./deployment/scripts/maintenance_all.sh

# Restart services
sudo systemctl restart app.service nginx postgresql

# Check status
./deployment/scripts/check_services.sh
```
