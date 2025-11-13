# Flask Application Deployment Resources

Complete deployment infrastructure for Flask application with PostgreSQL, Gunicorn, Nginx, and automated backups.

## Directory Structure

```
deployment/
├── config/              # Configuration files
│   ├── app.service         # Systemd service file
│   ├── nginx.conf          # Nginx configuration
│   ├── gunicorn_config.py  # Gunicorn settings
│   ├── supervisor.conf     # Supervisor configuration (alternative)
│   └── logrotate.conf      # Log rotation configuration
├── scripts/             # Automation scripts
│   ├── backup.sh                      # Automated backup script
│   ├── restore_backup.sh              # Database restore script
│   ├── migrate_sqlite_to_postgres.py  # Database migration
│   ├── pre_migration_backup.sh        # Pre-migration backup
│   ├── init_database.py               # Database initialization
│   ├── test_email.py                  # Email configuration test
│   ├── monitor_health.sh              # Health monitoring
│   └── db_maintenance.sh              # Database maintenance
└── docs/                # Documentation
    ├── TRADITIONAL_DEPLOYMENT.md  # Ubuntu deployment guide
    ├── DATABASE_MIGRATION.md      # Migration procedures
    ├── INITIAL_SETUP.md           # First-time setup
    ├── BACKUP_RECOVERY.md         # Backup strategies
    ├── MONITORING.md              # Monitoring setup
    └── MAINTENANCE.md             # Maintenance procedures
```

## Quick Start

### 1. Traditional Deployment (Ubuntu 22.04 LTS)

```bash
# Follow the comprehensive guide
cat deployment/docs/TRADITIONAL_DEPLOYMENT.md

# Or use quick setup
sudo deployment/scripts/quick_deploy.sh
```

### 2. Initial Setup

```bash
# Initialize database with seed data
python deployment/scripts/init_database.py

# Test email configuration
python deployment/scripts/test_email.py --to admin@example.com

# Verify system health
python deployment/scripts/system_check.py
```

### 3. Configure Automated Backups

```bash
# Set up daily backups
crontab -e

# Add this line:
0 1 * * * /home/appuser/app/deployment/scripts/backup.sh >> /home/appuser/app/logs/backup.log 2>&1
```

### 4. Set Up Monitoring

```bash
# Configure health monitoring
./deployment/scripts/monitor_health.sh

# Add to cron (every 5 minutes)
*/5 * * * * /home/appuser/app/deployment/scripts/monitor_health.sh
```

## Configuration Files

### Systemd Service

Place `deployment/config/app.service` in `/etc/systemd/system/app.service`

```bash
sudo cp deployment/config/app.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable app.service
sudo systemctl start app.service
```

### Nginx

Place `deployment/config/nginx.conf` in `/etc/nginx/sites-available/app`

```bash
sudo cp deployment/config/nginx.conf /etc/nginx/sites-available/app
sudo ln -s /etc/nginx/sites-available/app /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Log Rotation

Place `deployment/config/logrotate.conf` in `/etc/logrotate.d/app`

```bash
sudo cp deployment/config/logrotate.conf /etc/logrotate.d/app
sudo logrotate -d /etc/logrotate.d/app  # Test
```

## Scripts

### Backup Scripts

```bash
# Create backup
./deployment/scripts/backup.sh

# Full backup (database + files)
./deployment/scripts/backup.sh --full

# Restore backup
./deployment/scripts/restore_backup.sh backup_file.sql.gz
```

### Database Scripts

```bash
# Initialize database
python deployment/scripts/init_database.py

# Database maintenance
./deployment/scripts/db_maintenance.sh

# Migrate SQLite to PostgreSQL
python deployment/scripts/migrate_sqlite_to_postgres.py \
    --sqlite-db instance/app.db \
    --postgres-url postgresql://user:pass@localhost/dbname
```

### Monitoring Scripts

```bash
# Health check
./deployment/scripts/monitor_health.sh

# Check services
./deployment/scripts/check_services.sh

# Database maintenance
./deployment/scripts/db_maintenance.sh
```

## Documentation

### Deployment Guides

1. **[Traditional Deployment](docs/TRADITIONAL_DEPLOYMENT.md)** - Complete Ubuntu deployment guide
   - System preparation
   - Application setup
   - Database configuration
   - Gunicorn and Nginx setup
   - SSL certificates
   - Process management

2. **[Database Migration](docs/DATABASE_MIGRATION.md)** - Database migration procedures
   - Flask-Migrate usage
   - SQLite to PostgreSQL migration
   - Rollback procedures
   - Best practices

3. **[Initial Setup](docs/INITIAL_SETUP.md)** - First-time configuration
   - Database initialization
   - Admin user creation
   - Email/SMTP testing
   - Scraper testing

4. **[Backup & Recovery](docs/BACKUP_RECOVERY.md)** - Backup strategies
   - Automated backups
   - Restore procedures
   - Offsite backups (S3)
   - Disaster recovery

5. **[Monitoring](docs/MONITORING.md)** - Monitoring and alerting
   - Application logs
   - Health checks
   - Error tracking
   - Daily summary reports

6. **[Maintenance](docs/MAINTENANCE.md)** - Maintenance procedures
   - Updating dependencies
   - Security patches
   - Database optimization
   - Log management

## Environment Variables

Required environment variables in `.env`:

```bash
# Flask
FLASK_APP=app.py
FLASK_ENV=production
SECRET_KEY=<generate-secure-key>

# Database
DATABASE_URL=postgresql://user:password@localhost/database

# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=app-password

# Admin
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=<secure-password>

# Application
APP_NAME=Territory Manager
APP_URL=https://yourdomain.com
UPLOAD_FOLDER=/home/appuser/app/uploads

# Monitoring
ALERT_EMAIL=admin@yourdomain.com
HEALTH_URL=http://localhost:8000/health

# Backup
BACKUP_DIR=/home/appuser/backups
BACKUP_RETENTION_DAYS=30
S3_BUCKET=s3://your-bucket/backups  # Optional
```

## Common Tasks

### Deploy Updates

```bash
cd /home/appuser/app
source venv/bin/activate
git pull origin main
pip install -r requirements.txt
flask db upgrade
sudo systemctl restart app.service
```

### View Logs

```bash
# Application logs
tail -f /home/appuser/app/logs/app.log

# All logs
tail -f /home/appuser/app/logs/*.log

# System logs
sudo journalctl -u app.service -f
```

### Restart Services

```bash
# Application
sudo systemctl restart app.service

# All services
sudo systemctl restart app.service nginx postgresql
```

### Database Operations

```bash
# Backup database
./deployment/scripts/backup.sh

# Restore database
./deployment/scripts/restore_backup.sh backup.sql.gz

# Database maintenance
./deployment/scripts/db_maintenance.sh

# Migrations
flask db upgrade
flask db downgrade -1
```

## Monitoring Endpoints

- `/health` - Basic health check
- `/health/detailed` - Detailed health check (admin only)

Test:
```bash
curl https://yourdomain.com/health
```

## Troubleshooting

### Application Won't Start

```bash
sudo systemctl status app.service
sudo journalctl -u app.service -n 50
tail -f /home/appuser/app/logs/app.log
```

### Database Issues

```bash
sudo systemctl status postgresql
psql -U appuser -d app_production
tail -f /var/log/postgresql/postgresql-14-main.log
```

### Nginx Issues

```bash
sudo nginx -t
sudo systemctl status nginx
tail -f /var/log/nginx/error.log
```

## Security Checklist

- [ ] Change default admin password
- [ ] Configure firewall (ufw)
- [ ] Set up SSL certificate
- [ ] Enable fail2ban (optional)
- [ ] Configure automatic security updates
- [ ] Restrict SSH access
- [ ] Set up backup encryption (optional)
- [ ] Review file permissions
- [ ] Configure rate limiting in Nginx
- [ ] Enable HTTPS-only

## Support

For issues with deployment:

1. Check relevant documentation in `deployment/docs/`
2. Review logs in `/home/appuser/app/logs/`
3. Run health checks: `./deployment/scripts/monitor_health.sh`
4. Verify services: `./deployment/scripts/check_services.sh`

## License

This deployment infrastructure is part of the Flask application project.
