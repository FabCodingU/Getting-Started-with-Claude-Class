# Initial Setup Guide

This guide covers the initial setup and configuration of the Flask application after deployment.

## Table of Contents

- [First-Time Setup](#first-time-setup)
- [Database Initialization](#database-initialization)
- [Seed Data](#seed-data)
- [Admin User Creation](#admin-user-creation)
- [Configuration Wizard](#configuration-wizard)
- [Email/SMTP Testing](#emailsmtp-testing)
- [Scraper Testing](#scraper-testing)
- [Verification](#verification)

## First-Time Setup

### Prerequisites

- Application deployed and running
- Database created and configured
- Environment variables configured in `.env`

### Quick Setup

Run the automated setup script:

```bash
cd /home/appuser/app
source venv/bin/activate
python deployment/scripts/init_database.py
```

This will:
1. Initialize the database schema
2. Create sample territories
3. Create admin user
4. Run system checks

## Database Initialization

### Automatic Initialization

The init script handles database setup:

```bash
cd /home/appuser/app
source venv/bin/activate

# Run database migrations
flask db upgrade

# Initialize with seed data
python deployment/scripts/init_database.py
```

### Manual Initialization

If you prefer manual setup:

```bash
# Initialize database schema
flask db upgrade

# Verify tables created
psql -U appuser -d app_production -c "\dt"
```

Expected tables:
- users
- territories
- assignments
- scrape_results
- scrape_logs
- alembic_version

### Database Schema Verification

```bash
# Check table structure
psql -U appuser -d app_production << EOF
\d+ users
\d+ territories
\d+ assignments
\d+ scrape_results
EOF
```

## Seed Data

### Sample Territories

The initialization script creates sample territories for testing:

```python
territories = [
    {
        'name': 'Territory A',
        'description': 'Downtown commercial district',
        'zip_codes': ['10001', '10002', '10003'],
        'active': True
    },
    {
        'name': 'Territory B',
        'description': 'Suburban residential area',
        'zip_codes': ['20001', '20002'],
        'active': True
    },
    {
        'name': 'Territory C',
        'description': 'Industrial zone',
        'zip_codes': ['30001'],
        'active': False
    }
]
```

### Custom Seed Data

Create your own seed data:

```bash
nano deployment/scripts/custom_seed_data.py
```

Example custom seed script:

```python
#!/usr/bin/env python3
"""Custom seed data for production"""

from app import create_app, db
from app.models import Territory, User
from werkzeug.security import generate_password_hash

def seed_production_data():
    app = create_app()

    with app.app_context():
        # Create territories
        territories = [
            Territory(
                name='North Region',
                description='Northern sales territory',
                zip_codes=['12345', '12346', '12347'],
                active=True
            ),
            # Add more territories...
        ]

        for territory in territories:
            db.session.add(territory)

        db.session.commit()
        print(f"Created {len(territories)} territories")

if __name__ == '__main__':
    seed_production_data()
```

Run custom seed:

```bash
python deployment/scripts/custom_seed_data.py
```

## Admin User Creation

### Automatic Admin Creation

The init script creates a default admin user:

```
Email: admin@example.com
Password: (from ADMIN_PASSWORD env variable)
Role: Administrator
```

### Manual Admin Creation

Create admin user manually:

```bash
cd /home/appuser/app
source venv/bin/activate
python deployment/scripts/create_admin.py
```

Or use Flask shell:

```bash
flask shell
```

```python
from app import db
from app.models import User
from werkzeug.security import generate_password_hash

admin = User(
    email='admin@yourdomain.com',
    username='admin',
    password_hash=generate_password_hash('SecurePassword123!'),
    role='admin',
    active=True,
    email_verified=True
)

db.session.add(admin)
db.session.commit()
print(f"Admin user created: {admin.email}")
exit()
```

### Change Admin Password

```bash
python deployment/scripts/change_password.py --email admin@yourdomain.com
```

## Configuration Wizard

### Interactive Setup

Run the configuration wizard:

```bash
python deployment/scripts/config_wizard.py
```

The wizard will guide you through:
1. Database connection
2. Email/SMTP settings
3. Application settings
4. Admin user creation
5. Initial territory setup

### Configuration File

The wizard creates/updates `.env` file:

```bash
# Generated configuration
FLASK_APP=app.py
FLASK_ENV=production
SECRET_KEY=<generated-key>

# Database
DATABASE_URL=postgresql://appuser:password@localhost/app_production

# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=app-specific-password

# Application
APP_NAME=Territory Manager
APP_URL=https://yourdomain.com
```

### Verify Configuration

```bash
python deployment/scripts/verify_config.py
```

Output:
```
✓ Database connection: OK
✓ Email configuration: OK
✓ Upload directory: OK (writable)
✓ Log directory: OK (writable)
✓ Admin user: OK (exists)
```

## Email/SMTP Testing

### Test Email Configuration

```bash
python deployment/scripts/test_email.py --to test@example.com
```

### Manual Email Test

```bash
flask shell
```

```python
from flask_mail import Message
from app import mail

msg = Message(
    'Test Email',
    recipients=['test@example.com'],
    body='This is a test email from your Flask application'
)

mail.send(msg)
print("Email sent successfully!")
exit()
```

### Gmail App Password Setup

For Gmail SMTP:

1. Enable 2-factor authentication on your Google account
2. Go to: https://myaccount.google.com/apppasswords
3. Generate an app password for "Mail"
4. Use this password in MAIL_PASSWORD

### SMTP Troubleshooting

Common issues:

```bash
# Test SMTP connection
python -c "
import smtplib
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('your-email@gmail.com', 'app-password')
print('SMTP connection successful!')
server.quit()
"
```

## Scraper Testing

### Dry Run Test

Test scraper without saving data:

```bash
python deployment/scripts/test_scraper.py --dry-run
```

### Test Scraper on Sample URL

```bash
python deployment/scripts/test_scraper.py \
    --url https://example.com \
    --territory 1
```

### Run Full Scraper Test

```bash
# Scrape all active territories
flask scrape --test

# Scrape specific territory
flask scrape --territory-id 1 --test
```

### Verify Scraper Results

```bash
# Check scraper logs
tail -f /home/appuser/app/logs/scraper.log

# Query database for results
psql -U appuser -d app_production -c "SELECT * FROM scrape_results LIMIT 5;"
```

### Scraper Configuration

Edit scraper settings:

```bash
nano .env
```

```bash
# Scraper settings
SCRAPER_USER_AGENT=Mozilla/5.0 (compatible; TerritoryBot/1.0)
SCRAPER_DELAY=2  # Seconds between requests
SCRAPER_TIMEOUT=30  # Request timeout
SCRAPER_MAX_RETRIES=3
SCRAPER_CONCURRENT_REQUESTS=5
```

### Scheduled Scraper Setup

Set up cron job for regular scraping:

```bash
crontab -e
```

Add:
```bash
# Run scraper daily at 2 AM
0 2 * * * cd /home/appuser/app && /home/appuser/app/venv/bin/python -m flask scrape >> /home/appuser/app/logs/scraper_cron.log 2>&1
```

## Verification

### System Health Check

```bash
curl https://yourdomain.com/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Application Checklist

Run comprehensive checks:

```bash
python deployment/scripts/system_check.py
```

Output:
```
System Health Check
===================

✓ Application: Running
✓ Database: Connected
✓ Database Tables: All present
✓ Admin User: Exists
✓ Email: Configured
✓ Uploads Directory: Writable
✓ Logs Directory: Writable
✓ Gunicorn: 4 workers running
✓ Nginx: Running
✓ SSL Certificate: Valid (89 days remaining)

Summary: All checks passed!
```

### Manual Verification Steps

1. **Database Connection**
   ```bash
   psql -U appuser -d app_production -c "SELECT COUNT(*) FROM users;"
   ```

2. **Web Application**
   ```bash
   curl -I https://yourdomain.com
   # Should return: HTTP/2 200
   ```

3. **Admin Login**
   - Visit: https://yourdomain.com/login
   - Login with admin credentials
   - Verify dashboard access

4. **File Upload**
   - Upload a test file through the web interface
   - Verify file exists: `ls /home/appuser/app/uploads/`

5. **Territory Management**
   - Create a new territory
   - Assign territory to user
   - Verify in database

### Log Files Check

```bash
# Application logs
tail -50 /home/appuser/app/logs/app.log

# Gunicorn logs
tail -50 /home/appuser/app/logs/gunicorn_error.log

# Nginx logs
sudo tail -50 /var/log/nginx/app_error.log

# System logs
sudo journalctl -u app.service -n 50
```

## Post-Setup Tasks

### 1. Secure the Application

```bash
# Change default admin password
python deployment/scripts/change_password.py --email admin@example.com

# Remove or disable test accounts
flask shell
```

```python
from app import db
from app.models import User

# Remove test users
User.query.filter(User.email.like('%test%')).delete()
db.session.commit()
```

### 2. Configure Backups

```bash
# Test backup script
./deployment/scripts/backup.sh

# Set up automated backups
crontab -e
```

Add:
```bash
# Daily backup at 1 AM
0 1 * * * /home/appuser/app/deployment/scripts/backup.sh >> /home/appuser/app/logs/backup.log 2>&1
```

### 3. Set Up Monitoring

```bash
# Configure monitoring
./deployment/scripts/setup_monitoring.sh

# Test health checks
curl https://yourdomain.com/health
```

### 4. Configure Alerts

Edit monitoring configuration:

```bash
nano deployment/config/monitoring.yaml
```

### 5. Review Security Settings

```bash
# Check file permissions
ls -la /home/appuser/app/
ls -la /home/appuser/app/uploads/

# Review firewall rules
sudo ufw status

# Check SSL certificate
sudo certbot certificates
```

## Troubleshooting

### Database Connection Fails

```bash
# Test PostgreSQL connection
psql -U appuser -d app_production -h localhost

# Check PostgreSQL status
sudo systemctl status postgresql

# Review logs
sudo tail -f /var/log/postgresql/postgresql-14-main.log
```

### Admin User Can't Login

```bash
# Reset admin password
python deployment/scripts/change_password.py --email admin@yourdomain.com

# Verify user exists
psql -U appuser -d app_production -c "SELECT email, role, active FROM users WHERE role = 'admin';"
```

### Email Not Sending

```bash
# Test SMTP connection
python deployment/scripts/test_email.py --to your-email@example.com

# Check email logs
tail -f /home/appuser/app/logs/app.log | grep -i mail
```

### Scraper Not Working

```bash
# Test scraper
python deployment/scripts/test_scraper.py --url https://example.com --dry-run

# Check scraper logs
tail -f /home/appuser/app/logs/scraper.log

# Verify network connectivity
curl -I https://example.com
```

### Application Not Starting

```bash
# Check service status
sudo systemctl status app.service

# View recent logs
sudo journalctl -u app.service -n 100

# Test Gunicorn manually
cd /home/appuser/app
source venv/bin/activate
gunicorn -c gunicorn_config.py app:app
```

## Next Steps

After completing initial setup:

1. Review deployment documentation
2. Set up automated backups
3. Configure monitoring and alerts
4. Perform security hardening
5. Train users on the system
6. Document custom workflows

## Quick Reference Commands

```bash
# Check application status
sudo systemctl status app.service

# View logs
tail -f /home/appuser/app/logs/app.log

# Restart application
sudo systemctl restart app.service

# Run database migrations
flask db upgrade

# Create admin user
python deployment/scripts/create_admin.py

# Test email
python deployment/scripts/test_email.py --to test@example.com

# Test scraper
python deployment/scripts/test_scraper.py --dry-run

# System health check
python deployment/scripts/system_check.py

# Backup database
./deployment/scripts/backup.sh
```
