# Traditional Deployment Guide

This guide covers deploying the Flask application on Ubuntu 22.04 LTS with Gunicorn, Nginx, and PostgreSQL.

## Table of Contents

- [Prerequisites](#prerequisites)
- [System Preparation](#system-preparation)
- [Application Setup](#application-setup)
- [Database Setup](#database-setup)
- [Gunicorn Configuration](#gunicorn-configuration)
- [Nginx Configuration](#nginx-configuration)
- [SSL Certificate](#ssl-certificate)
- [Process Management](#process-management)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

## Prerequisites

- Ubuntu 22.04 LTS server with root access
- Domain name pointing to your server
- At least 2GB RAM, 2 CPU cores
- 20GB+ disk space

## System Preparation

### 1. Update System

```bash
sudo apt update
sudo apt upgrade -y
```

### 2. Install System Dependencies

```bash
sudo apt install -y python3.10 python3.10-venv python3-pip \
    postgresql postgresql-contrib \
    nginx \
    supervisor \
    git \
    certbot python3-certbot-nginx \
    logrotate \
    build-essential libpq-dev
```

### 3. Create Application User

```bash
sudo useradd -m -s /bin/bash appuser
sudo usermod -aG sudo appuser
```

## Application Setup

### 1. Clone Repository

```bash
sudo su - appuser
cd /home/appuser
git clone <your-repository-url> app
cd app
```

### 2. Create Virtual Environment

```bash
python3.10 -m venv venv
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### 4. Create Environment Configuration

```bash
cp .env.example .env
nano .env
```

Edit the `.env` file with your production settings:

```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=production
SECRET_KEY=<generate-a-secure-random-key>

# Database Configuration
DATABASE_URL=postgresql://appuser:secure_password@localhost/app_production

# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-specific-password
MAIL_DEFAULT_SENDER=noreply@yourdomain.com

# Admin Configuration
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=<secure-admin-password>

# Application Settings
APP_NAME=Territory Manager
APP_URL=https://yourdomain.com
UPLOAD_FOLDER=/home/appuser/app/uploads
MAX_CONTENT_LENGTH=16777216  # 16MB

# Scraper Configuration
SCRAPER_USER_AGENT=Mozilla/5.0 (compatible; TerritoryBot/1.0)
SCRAPER_DELAY=2
SCRAPER_TIMEOUT=30

# Backup Configuration
BACKUP_DIR=/home/appuser/backups
BACKUP_RETENTION_DAYS=30
```

Generate a secure secret key:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Create Required Directories

```bash
mkdir -p /home/appuser/app/uploads
mkdir -p /home/appuser/app/logs
mkdir -p /home/appuser/backups
chmod 755 /home/appuser/app/uploads
```

## Database Setup

### 1. Create PostgreSQL Database and User

```bash
sudo -u postgres psql
```

In PostgreSQL prompt:

```sql
CREATE DATABASE app_production;
CREATE USER appuser WITH PASSWORD 'secure_password';
ALTER ROLE appuser SET client_encoding TO 'utf8';
ALTER ROLE appuser SET default_transaction_isolation TO 'read committed';
ALTER ROLE appuser SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE app_production TO appuser;
\q
```

### 2. Initialize Database

```bash
cd /home/appuser/app
source venv/bin/activate
flask db upgrade
python3 deployment/scripts/init_database.py
```

### 3. Configure PostgreSQL for Better Performance

```bash
sudo nano /etc/postgresql/14/main/postgresql.conf
```

Add/modify these settings:

```ini
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
work_mem = 4MB
min_wal_size = 1GB
max_wal_size = 4GB
```

Restart PostgreSQL:

```bash
sudo systemctl restart postgresql
```

## Gunicorn Configuration

### 1. Create Gunicorn Configuration File

```bash
nano /home/appuser/app/gunicorn_config.py
```

See `deployment/config/gunicorn_config.py` for the complete configuration.

### 2. Test Gunicorn

```bash
cd /home/appuser/app
source venv/bin/activate
gunicorn -c gunicorn_config.py app:app
```

Press Ctrl+C to stop after verifying it starts correctly.

## Nginx Configuration

### 1. Create Nginx Site Configuration

```bash
sudo nano /etc/nginx/sites-available/app
```

See `deployment/config/nginx.conf` for the complete configuration.

### 2. Enable Site and Test Configuration

```bash
sudo ln -s /etc/nginx/sites-available/app /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default  # Remove default site
sudo nginx -t
sudo systemctl restart nginx
```

### 3. Configure Firewall

```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw enable
```

## SSL Certificate

### 1. Install Let's Encrypt Certificate

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

Follow the prompts:
- Enter your email address
- Agree to terms of service
- Choose to redirect HTTP to HTTPS (option 2)

### 2. Test Auto-Renewal

```bash
sudo certbot renew --dry-run
```

Certbot will automatically renew certificates before they expire.

### 3. Set Up Auto-Renewal Notification

Add to `/etc/cron.daily/certbot-renewal-check`:

```bash
#!/bin/bash
certbot renew --quiet --deploy-hook "systemctl reload nginx"
```

Make it executable:

```bash
sudo chmod +x /etc/cron.daily/certbot-renewal-check
```

## Process Management

### 1. Create Systemd Service

```bash
sudo nano /etc/systemd/system/app.service
```

See `deployment/config/app.service` for the complete configuration.

### 2. Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable app.service
sudo systemctl start app.service
```

### 3. Check Service Status

```bash
sudo systemctl status app.service
```

### 4. Alternative: Supervisor Configuration (Optional)

If you prefer Supervisor over systemd:

```bash
sudo nano /etc/supervisor/conf.d/app.conf
```

See `deployment/config/supervisor.conf` for the complete configuration.

Enable with Supervisor:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start app
```

## Verification

### 1. Check All Services

```bash
# Check application
sudo systemctl status app.service

# Check Nginx
sudo systemctl status nginx

# Check PostgreSQL
sudo systemctl status postgresql

# Check logs
sudo tail -f /home/appuser/app/logs/app.log
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### 2. Test Application

```bash
# Test health endpoint
curl https://yourdomain.com/health

# Test home page
curl -I https://yourdomain.com
```

### 3. Verify SSL Certificate

```bash
sudo certbot certificates
```

Visit `https://www.ssllabs.com/ssltest/` and test your domain.

## Troubleshooting

### Application Won't Start

```bash
# Check logs
sudo journalctl -u app.service -n 50
tail -f /home/appuser/app/logs/app.log

# Check if port is in use
sudo netstat -tlnp | grep 8000

# Verify virtual environment
source /home/appuser/app/venv/bin/activate
which python
python --version
```

### Database Connection Issues

```bash
# Test PostgreSQL connection
sudo -u postgres psql -c "SELECT version();"

# Test with application user
psql -U appuser -d app_production -h localhost

# Check PostgreSQL logs
sudo tail -f /var/log/postgresql/postgresql-14-main.log
```

### Nginx Issues

```bash
# Test configuration
sudo nginx -t

# Check error logs
sudo tail -f /var/log/nginx/error.log

# Verify proxy settings
curl -I http://localhost:8000
```

### Permission Issues

```bash
# Fix application directory permissions
sudo chown -R appuser:appuser /home/appuser/app
chmod 755 /home/appuser/app/uploads

# Fix log directory permissions
sudo chown -R appuser:appuser /home/appuser/app/logs
chmod 755 /home/appuser/app/logs
```

### Performance Issues

```bash
# Check system resources
htop
df -h
free -h

# Check application workers
ps aux | grep gunicorn

# Monitor PostgreSQL
sudo -u postgres psql -c "SELECT * FROM pg_stat_activity;"
```

## Service Management Commands

```bash
# Restart application
sudo systemctl restart app.service

# Restart Nginx
sudo systemctl restart nginx

# Restart PostgreSQL
sudo systemctl restart postgresql

# View all services
sudo systemctl list-units --type=service --state=running

# Reload application (graceful)
sudo systemctl reload app.service
```

## Daily Operations

### Deploy Updates

```bash
cd /home/appuser/app
source venv/bin/activate
git pull origin main
pip install -r requirements.txt
flask db upgrade
sudo systemctl restart app.service
```

### View Real-time Logs

```bash
# Application logs
tail -f /home/appuser/app/logs/app.log

# Access logs
sudo tail -f /var/log/nginx/access.log

# Error logs
sudo tail -f /var/log/nginx/error.log

# System logs
sudo journalctl -u app.service -f
```

### Backup Database

```bash
/home/appuser/app/deployment/scripts/backup.sh
```

### Check Disk Space

```bash
df -h
du -sh /home/appuser/app
du -sh /home/appuser/backups
```

## Security Hardening

### 1. Configure Fail2Ban (Optional)

```bash
sudo apt install fail2ban
sudo nano /etc/fail2ban/jail.local
```

Add:

```ini
[nginx-limit-req]
enabled = true
filter = nginx-limit-req
action = iptables-multiport[name=ReqLimit, port="http,https", protocol=tcp]
logpath = /var/log/nginx/error.log
findtime = 600
bantime = 7200
maxretry = 10
```

### 2. Regular Security Updates

```bash
# Enable automatic security updates
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 3. Restrict SSH Access

```bash
sudo nano /etc/ssh/sshd_config
```

Set:

```
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

Restart SSH:

```bash
sudo systemctl restart sshd
```

## Next Steps

- Set up automated backups (see `deployment/docs/BACKUP_RECOVERY.md`)
- Configure monitoring (see `deployment/docs/MONITORING.md`)
- Review maintenance procedures (see `deployment/docs/MAINTENANCE.md`)
- Set up database migrations (see `deployment/docs/DATABASE_MIGRATION.md`)
