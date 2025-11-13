# Monitoring and Alerting Guide

Comprehensive monitoring setup for Flask application with automated alerts and health checks.

## Table of Contents

- [Monitoring Overview](#monitoring-overview)
- [Application Logs](#application-logs)
- [Health Check Endpoint](#health-check-endpoint)
- [Error Tracking](#error-tracking)
- [Uptime Monitoring](#uptime-monitoring)
- [System Monitoring](#system-monitoring)
- [Scraper Monitoring](#scraper-monitoring)
- [Email Alerts](#email-alerts)
- [Daily Summary Reports](#daily-summary-reports)
- [Log Analysis](#log-analysis)

## Monitoring Overview

### What We Monitor

1. **Application Health**
   - HTTP endpoints responsiveness
   - Database connectivity
   - Service status (Gunicorn, Nginx, PostgreSQL)

2. **System Resources**
   - CPU usage
   - Memory usage
   - Disk space
   - Network connectivity

3. **Application Performance**
   - Response times
   - Error rates
   - Request counts

4. **Scraper Operations**
   - Scrape success/failure rates
   - Data quality issues
   - Schedule adherence

5. **Security Events**
   - Failed login attempts
   - Unusual access patterns
   - Certificate expiration

## Application Logs

### Log Files Location

```
/home/appuser/app/logs/
├── app.log                    # Main application log
├── gunicorn_access.log        # HTTP access log
├── gunicorn_error.log         # Gunicorn errors
├── scraper.log                # Scraper operations
├── backup.log                 # Backup operations
└── error.log                  # Application errors
```

### Log Configuration

Edit logging configuration in `app.py`:

```python
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
if not app.debug:
    # Application log
    file_handler = RotatingFileHandler(
        'logs/app.log',
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)

    # Error log
    error_handler = RotatingFileHandler(
        'logs/error.log',
        maxBytes=10485760,
        backupCount=10
    )
    error_handler.setFormatter(logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    ))
    error_handler.setLevel(logging.ERROR)
    app.logger.addHandler(error_handler)

    app.logger.setLevel(logging.INFO)
    app.logger.info('Application startup')
```

### View Logs

```bash
# Tail all logs
tail -f /home/appuser/app/logs/*.log

# Application log only
tail -f /home/appuser/app/logs/app.log

# Error log only
tail -f /home/appuser/app/logs/error.log

# Last 100 lines
tail -100 /home/appuser/app/logs/app.log

# Search for errors
grep -i error /home/appuser/app/logs/app.log

# Search with context
grep -C 5 "500" /home/appuser/app/logs/gunicorn_access.log
```

## Health Check Endpoint

### Create Health Check Route

Add to your Flask app:

```python
@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')

        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': 'connected',
            'version': app.config.get('VERSION', '1.0.0')
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'error': str(e)
        }), 503

@app.route('/health/detailed')
@login_required
@admin_required
def health_check_detailed():
    """Detailed health check for administrators"""
    health = {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'checks': {}
    }

    # Database check
    try:
        db.session.execute('SELECT 1')
        health['checks']['database'] = 'OK'
    except Exception as e:
        health['checks']['database'] = f'FAILED: {str(e)}'
        health['status'] = 'unhealthy'

    # Disk space check
    import shutil
    disk = shutil.disk_usage('/')
    disk_percent = (disk.used / disk.total) * 100
    health['checks']['disk_space'] = {
        'percent_used': round(disk_percent, 2),
        'free_gb': round(disk.free / (1024**3), 2)
    }
    if disk_percent > 90:
        health['status'] = 'degraded'

    # Check recent errors
    try:
        error_count = ErrorLog.query.filter(
            ErrorLog.created_at >= datetime.utcnow() - timedelta(hours=1)
        ).count()
        health['checks']['recent_errors'] = error_count
        if error_count > 10:
            health['status'] = 'degraded'
    except:
        pass

    status_code = 200 if health['status'] == 'healthy' else 503
    return jsonify(health), status_code
```

### Test Health Check

```bash
# Basic health check
curl https://yourdomain.com/health

# Detailed health check (requires authentication)
curl -u admin:password https://yourdomain.com/health/detailed
```

## Error Tracking

### Email Alerts for Errors

Add error handler to send emails:

```python
from flask_mail import Message

if not app.debug:
    # Email handler for critical errors
    if app.config.get('MAIL_SERVER'):
        mail_handler = SMTPHandler(
            mailhost=(app.config['MAIL_SERVER'], app.config['MAIL_PORT']),
            fromaddr=app.config['MAIL_DEFAULT_SENDER'],
            toaddrs=app.config.get('ADMIN_EMAIL'),
            subject='Application Error',
            credentials=(app.config['MAIL_USERNAME'], app.config['MAIL_PASSWORD']),
            secure=() if app.config['MAIL_USE_TLS'] else None
        )
        mail_handler.setLevel(logging.ERROR)
        mail_handler.setFormatter(logging.Formatter('''
        Message type:       %(levelname)s
        Location:           %(pathname)s:%(lineno)d
        Module:             %(module)s
        Function:           %(funcName)s
        Time:               %(asctime)s

        Message:

        %(message)s
        '''))
        app.logger.addHandler(mail_handler)
```

### Error Tracking Script

```bash
# deployment/scripts/check_errors.sh
./deployment/scripts/check_errors.sh
```

## Uptime Monitoring

### External Monitoring Services

Use external services to monitor uptime:

1. **UptimeRobot** (Free tier available)
   - Monitor: https://yourdomain.com/health
   - Check interval: 5 minutes
   - Alert via email/SMS

2. **Pingdom**
3. **StatusCake**
4. **Healthchecks.io**

### Self-Hosted Monitoring

Use the monitoring script:

```bash
# Run monitoring check
./deployment/scripts/monitor_health.sh

# Set up cron job (every 5 minutes)
crontab -e
```

Add:
```bash
*/5 * * * * /home/appuser/app/deployment/scripts/monitor_health.sh >> /home/appuser/app/logs/monitoring.log 2>&1
```

## System Monitoring

### Disk Space Monitoring

```bash
# Check disk space
df -h

# Monitor specific directory
du -sh /home/appuser/app/uploads
du -sh /home/appuser/backups

# Automated monitoring
./deployment/scripts/check_disk_space.sh
```

Alert when disk usage > 80%:

```bash
# Add to cron
0 */6 * * * /home/appuser/app/deployment/scripts/check_disk_space.sh
```

### Memory Usage Monitoring

```bash
# Check memory
free -h

# Check application memory
ps aux | grep gunicorn

# Top processes
htop
```

### CPU Monitoring

```bash
# Current CPU usage
top -bn1 | grep "Cpu(s)"

# Application CPU usage
ps aux | grep gunicorn | awk '{sum+=$3} END {print "CPU: "sum"%"}'
```

### Service Status Monitoring

```bash
./deployment/scripts/check_services.sh
```

Output:
```
Service Status Check
====================

✓ app.service:        active (running)
✓ postgresql:         active (running)
✓ nginx:              active (running)
✓ Health endpoint:    OK (200)
✓ Database:           Connected

All services operational
```

## Scraper Monitoring

### Scraper Log Analysis

```bash
# View scraper logs
tail -f /home/appuser/app/logs/scraper.log

# Count successful scrapes today
grep "Scrape completed" /home/appuser/app/logs/scraper.log | grep "$(date +%Y-%m-%d)" | wc -l

# Count failures
grep -i "error\|failed" /home/appuser/app/logs/scraper.log | grep "$(date +%Y-%m-%d)" | wc -l
```

### Scraper Monitoring Script

```bash
./deployment/scripts/monitor_scraper.sh
```

Reports:
- Last scrape time
- Success/failure rate
- Data quality issues
- Performance metrics

### Scraper Alerts

Alert on:
- Scraper hasn't run in 25 hours
- Success rate < 80%
- Excessive errors
- No data collected

## Email Alerts

### Configure Alert Recipients

Edit `.env`:

```bash
ALERT_EMAIL=admin@yourdomain.com
ALERT_EMAIL_CC=team@yourdomain.com
```

### Alert Types

1. **Critical Alerts** (Immediate)
   - Application down
   - Database connection lost
   - Disk space > 95%
   - SSL certificate expiring < 7 days

2. **Warning Alerts** (Within 1 hour)
   - High error rate
   - Disk space > 80%
   - Memory usage > 90%
   - Backup failed

3. **Info Alerts** (Daily summary)
   - Daily statistics
   - Backup completion
   - Performance metrics

### Test Alerts

```bash
# Test email alert
./deployment/scripts/test_alert.sh --type critical

# Test all alert types
./deployment/scripts/test_alert.sh --all
```

## Daily Summary Reports

### Configure Daily Summary

```bash
crontab -e
```

Add:
```bash
# Daily summary at 8 AM
0 8 * * * /home/appuser/app/deployment/scripts/daily_summary.sh | mail -s "Daily Application Summary" admin@yourdomain.com
```

### Summary Contents

```
Daily Application Summary - 2024-01-15
======================================

APPLICATION STATUS
------------------
✓ Uptime: 99.9%
✓ Total Requests: 12,345
✓ Average Response Time: 125ms
✓ Error Rate: 0.02%

SCRAPER OPERATIONS
------------------
✓ Scrapes Completed: 23
✓ Success Rate: 95.6%
✓ Records Collected: 1,234
⚠ Failed Territories: 1

SYSTEM RESOURCES
----------------
✓ CPU Usage: 23%
✓ Memory Usage: 45%
⚠ Disk Usage: 76%
✓ Database Size: 2.3 GB

BACKUPS
-------
✓ Last Backup: 2024-01-15 01:00
✓ Backup Size: 125 MB
✓ Offsite Sync: Completed

ERRORS (Last 24h)
-----------------
⚠ Total Errors: 3
- Database timeout: 2
- Network error: 1

RECOMMENDATIONS
---------------
- Consider increasing database connection pool
- Monitor disk space growth
```

## Log Analysis

### Analyze Access Patterns

```bash
# Most accessed endpoints
awk '{print $7}' /var/log/nginx/app_access.log | sort | uniq -c | sort -rn | head -10

# Response codes distribution
awk '{print $9}' /var/log/nginx/app_access.log | sort | uniq -c | sort -rn

# Top IP addresses
awk '{print $1}' /var/log/nginx/app_access.log | sort | uniq -c | sort -rn | head -10

# Requests per hour
awk '{print $4}' /var/log/nginx/app_access.log | cut -d: -f2 | sort | uniq -c

# Slow requests (> 1 second)
awk '$NF > 1000 {print $0}' /home/appuser/app/logs/gunicorn_access.log
```

### Error Analysis

```bash
# Most common errors
grep "ERROR" /home/appuser/app/logs/app.log | awk -F'in ' '{print $2}' | sort | uniq -c | sort -rn

# 500 errors
grep "500" /var/log/nginx/app_error.log | tail -20

# Database errors
grep -i "database\|psycopg2" /home/appuser/app/logs/error.log
```

### Performance Analysis

```bash
# Average response time
awk '{sum+=$NF; count++} END {print "Average:", sum/count, "ms"}' /home/appuser/app/logs/gunicorn_access.log

# 95th percentile
awk '{print $NF}' /home/appuser/app/logs/gunicorn_access.log | sort -n | awk '{a[NR]=$1} END {print a[int(NR*0.95)]}'
```

## Monitoring Dashboard

### Simple Status Page

Create a simple status page:

```bash
./deployment/scripts/generate_status_page.sh > /var/www/html/status.html
```

Access at: https://yourdomain.com/status.html

### Advanced Monitoring (Optional)

Consider setting up:

1. **Grafana + Prometheus**
   - Metrics visualization
   - Custom dashboards
   - Advanced alerting

2. **ELK Stack**
   - Elasticsearch
   - Logstash
   - Kibana

3. **New Relic / Datadog**
   - Application Performance Monitoring (APM)
   - Infrastructure monitoring

## Troubleshooting Monitoring

### Alerts Not Sending

```bash
# Test email configuration
./deployment/scripts/test_email.py --to admin@yourdomain.com

# Check mail logs
sudo tail -f /var/log/mail.log

# Test SMTP
python3 -c "import smtplib; s=smtplib.SMTP('smtp.gmail.com', 587); s.starttls(); print('OK')"
```

### Missing Logs

```bash
# Check log directory permissions
ls -la /home/appuser/app/logs/

# Check logrotate status
sudo logrotate -d /etc/logrotate.d/app

# Check disk space
df -h /home/appuser
```

### High False Positive Rate

Adjust monitoring thresholds in:
```bash
nano deployment/scripts/monitor_health.sh
```

## Quick Reference

```bash
# Check all services
./deployment/scripts/check_services.sh

# Monitor health
./deployment/scripts/monitor_health.sh

# Check disk space
./deployment/scripts/check_disk_space.sh

# Scraper status
./deployment/scripts/monitor_scraper.sh

# Daily summary
./deployment/scripts/daily_summary.sh

# Test alerts
./deployment/scripts/test_alert.sh

# View live logs
tail -f /home/appuser/app/logs/app.log

# Analyze errors
./deployment/scripts/check_errors.sh

# System status
systemctl status app.service
systemctl status nginx
systemctl status postgresql
```
