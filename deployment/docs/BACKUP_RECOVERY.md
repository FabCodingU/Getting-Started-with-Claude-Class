# Backup and Recovery Guide

Comprehensive guide for backing up and restoring your Flask application and database.

## Table of Contents

- [Backup Strategy](#backup-strategy)
- [Automated Backups](#automated-backups)
- [Manual Backups](#manual-backups)
- [Backup Verification](#backup-verification)
- [Restore Procedures](#restore-procedures)
- [Offsite Backups](#offsite-backups)
- [Backup Monitoring](#backup-monitoring)
- [Disaster Recovery](#disaster-recovery)

## Backup Strategy

### What Gets Backed Up

1. **PostgreSQL Database**
   - All application data
   - User accounts
   - Territories and assignments
   - Scrape results and logs

2. **File Uploads**
   - User-uploaded files
   - Processed documents
   - Generated reports

3. **Configuration Files** (optional)
   - Environment variables (.env)
   - Application configuration
   - Nginx configuration
   - SSL certificates

4. **Application Logs** (optional)
   - Application logs
   - Error logs
   - Access logs

### Backup Schedule

- **Daily**: Full database backup at 1 AM
- **Hourly**: Incremental backups (if using WAL archiving)
- **Weekly**: Full system backup including files
- **Before Updates**: Pre-deployment backup

### Retention Policy

- **Daily backups**: Keep for 30 days
- **Weekly backups**: Keep for 12 weeks (3 months)
- **Monthly backups**: Keep for 12 months
- **Before deployment**: Keep indefinitely

## Automated Backups

### Setup Automated Daily Backups

1. **Copy Backup Script**

```bash
cp deployment/scripts/backup.sh /home/appuser/app/
chmod +x /home/appuser/app/backup.sh
```

2. **Configure Cron Job**

```bash
crontab -e
```

Add:
```bash
# Daily backup at 1 AM
0 1 * * * /home/appuser/app/deployment/scripts/backup.sh >> /home/appuser/app/logs/backup.log 2>&1

# Weekly full backup (Sunday 2 AM)
0 2 * * 0 /home/appuser/app/deployment/scripts/backup.sh --full >> /home/appuser/app/logs/backup_weekly.log 2>&1
```

3. **Verify Cron Setup**

```bash
crontab -l
```

### Backup Script Configuration

Edit backup script settings:

```bash
nano deployment/scripts/backup.sh
```

Configure:
```bash
BACKUP_DIR="/home/appuser/backups"
RETENTION_DAYS=30
UPLOAD_DIR="/home/appuser/app/uploads"
COMPRESS=true
OFFSITE_SYNC=false
```

## Manual Backups

### Quick Database Backup

```bash
./deployment/scripts/backup.sh
```

### Full Backup (Database + Files)

```bash
./deployment/scripts/backup.sh --full
```

### Database Only

```bash
# Using pg_dump
pg_dump -U appuser -d app_production > backup_$(date +%Y%m%d_%H%M%S).sql

# Compressed backup
pg_dump -U appuser -d app_production | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz
```

### Files Only

```bash
# Backup uploads directory
tar -czf uploads_backup_$(date +%Y%m%d).tar.gz /home/appuser/app/uploads/

# Backup logs
tar -czf logs_backup_$(date +%Y%m%d).tar.gz /home/appuser/app/logs/
```

### Complete System Backup

```bash
./deployment/scripts/full_system_backup.sh
```

This creates a backup of:
- Database
- Uploads
- Configuration files
- Logs
- Application code

## Backup Verification

### Verify Backup Integrity

```bash
./deployment/scripts/verify_backup.sh /home/appuser/backups/backup_20240115_010000.sql.gz
```

Checks:
- File exists and is readable
- File size > 0
- Can decompress (if compressed)
- SQL syntax is valid

### Test Restore (Dry Run)

```bash
./deployment/scripts/restore_backup.sh --dry-run backup_20240115_010000.sql
```

### List Available Backups

```bash
./deployment/scripts/list_backups.sh
```

Output:
```
Available Backups
=================

Date                 Size      Type       File
----                 ----      ----       ----
2024-01-15 01:00    125 MB    Full       backup_20240115_010000.sql.gz
2024-01-14 01:00    124 MB    Full       backup_20240114_010000.sql.gz
2024-01-13 01:00    123 MB    Full       backup_20240113_010000.sql.gz
2024-01-12 01:00    122 MB    Full       backup_20240112_010000.sql.gz

Total: 4 backups, 494 MB
```

## Restore Procedures

### Restore Database from Backup

**⚠️ WARNING: This will overwrite existing data!**

1. **Stop Application**

```bash
sudo systemctl stop app.service
```

2. **Create Safety Backup**

```bash
pg_dump -U appuser -d app_production > safety_backup_$(date +%Y%m%d_%H%M%S).sql
```

3. **Drop and Recreate Database**

```bash
sudo -u postgres psql << EOF
DROP DATABASE app_production;
CREATE DATABASE app_production;
GRANT ALL PRIVILEGES ON DATABASE app_production TO appuser;
\q
EOF
```

4. **Restore from Backup**

```bash
# For uncompressed backup
psql -U appuser -d app_production < backup_20240115_010000.sql

# For compressed backup
gunzip -c backup_20240115_010000.sql.gz | psql -U appuser -d app_production
```

Or use the restore script:

```bash
./deployment/scripts/restore_backup.sh /home/appuser/backups/backup_20240115_010000.sql.gz
```

5. **Verify Restoration**

```bash
psql -U appuser -d app_production << EOF
-- Check tables
\dt

-- Check row counts
SELECT 'users' as table_name, COUNT(*) FROM users
UNION ALL
SELECT 'territories', COUNT(*) FROM territories
UNION ALL
SELECT 'assignments', COUNT(*) FROM assignments;

\q
EOF
```

6. **Start Application**

```bash
sudo systemctl start app.service
sudo systemctl status app.service
```

7. **Test Application**

```bash
curl https://yourdomain.com/health
```

### Restore Uploaded Files

```bash
# Extract backup
cd /home/appuser/app
rm -rf uploads.old
mv uploads uploads.old
tar -xzf /home/appuser/backups/uploads_backup_20240115.tar.gz

# Verify restoration
ls -lh uploads/
```

### Partial Restore (Specific Tables)

```bash
# Extract specific table from backup
pg_restore -U appuser -d app_production -t territories backup.dump

# Or from SQL file
psql -U appuser -d app_production << EOF
-- Drop existing table
DROP TABLE territories CASCADE;

-- Restore from backup (only this table)
\i backup_20240115_010000.sql

\q
EOF
```

## Offsite Backups

### AWS S3 Backup

1. **Install AWS CLI**

```bash
sudo apt install awscli
aws configure
```

2. **Configure S3 Sync**

Edit `deployment/scripts/backup.sh`:

```bash
OFFSITE_SYNC=true
S3_BUCKET="s3://your-bucket-name/backups"
```

3. **Manual S3 Upload**

```bash
aws s3 cp /home/appuser/backups/backup_20240115_010000.sql.gz \
    s3://your-bucket-name/backups/
```

4. **Automated S3 Sync**

```bash
# Sync all backups to S3
aws s3 sync /home/appuser/backups/ s3://your-bucket-name/backups/ \
    --storage-class STANDARD_IA
```

### Alternative: rsync to Remote Server

```bash
# One-time setup
ssh-keygen -t rsa -b 4096
ssh-copy-id backup@remote-server.com

# Sync backups
rsync -avz --delete \
    /home/appuser/backups/ \
    backup@remote-server.com:/backups/app/
```

Add to cron:
```bash
# Offsite sync every 6 hours
0 */6 * * * rsync -avz /home/appuser/backups/ backup@remote-server.com:/backups/app/ >> /home/appuser/app/logs/offsite_sync.log 2>&1
```

### Restore from S3

```bash
# List available backups
aws s3 ls s3://your-bucket-name/backups/

# Download specific backup
aws s3 cp s3://your-bucket-name/backups/backup_20240115_010000.sql.gz \
    /home/appuser/backups/

# Restore
./deployment/scripts/restore_backup.sh /home/appuser/backups/backup_20240115_010000.sql.gz
```

## Backup Monitoring

### Check Backup Status

```bash
./deployment/scripts/check_backups.sh
```

Output:
```
Backup Status Report
====================

Last Backup: 2024-01-15 01:00:15 (15 hours ago)
Backup Size: 125 MB
Status: ✓ HEALTHY

Recent Backups:
  ✓ 2024-01-15 01:00 (125 MB)
  ✓ 2024-01-14 01:00 (124 MB)
  ✓ 2024-01-13 01:00 (123 MB)

Warnings:
  None

Recommendations:
  - Backups are running normally
  - Consider offsite backup for disaster recovery
```

### Email Alerts for Backup Failures

Create monitoring script:

```bash
nano /home/appuser/app/deployment/scripts/backup_monitor.sh
```

```bash
#!/bin/bash
# Check if backup ran in last 25 hours

LAST_BACKUP=$(find /home/appuser/backups -name "backup_*.sql.gz" -mtime -1 | head -1)

if [ -z "$LAST_BACKUP" ]; then
    echo "WARNING: No backup found in last 24 hours!" | \
        mail -s "Backup Alert: No Recent Backup" admin@yourdomain.com
fi
```

Add to cron:
```bash
# Check backup status daily at 3 AM
0 3 * * * /home/appuser/app/deployment/scripts/backup_monitor.sh
```

## Disaster Recovery

### Complete System Recovery

If server is completely lost:

1. **Provision New Server**
   - Ubuntu 22.04 LTS
   - Same or better specs

2. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install postgresql nginx python3-pip git
   ```

3. **Clone Application**
   ```bash
   git clone <repository> /home/appuser/app
   ```

4. **Restore Configuration**
   - Copy `.env` file from backup
   - Copy SSL certificates
   - Copy Nginx config

5. **Restore Database**
   ```bash
   # Download from S3
   aws s3 cp s3://bucket/backups/latest.sql.gz .

   # Restore
   gunzip -c latest.sql.gz | psql -U appuser -d app_production
   ```

6. **Restore Files**
   ```bash
   # Download uploads from S3
   aws s3 sync s3://bucket/uploads/ /home/appuser/app/uploads/
   ```

7. **Start Services**
   ```bash
   sudo systemctl start postgresql
   sudo systemctl start app.service
   sudo systemctl start nginx
   ```

### Recovery Time Objectives (RTO)

- **Database Only**: 15-30 minutes
- **Database + Files**: 30-60 minutes
- **Complete System**: 2-4 hours

### Recovery Point Objectives (RPO)

- **With daily backups**: Up to 24 hours of data loss
- **With WAL archiving**: Near-zero data loss

## Backup Best Practices

### 1. Test Restores Regularly

```bash
# Monthly restore test (to staging)
./deployment/scripts/test_restore.sh
```

### 2. Document Recovery Procedures

Keep updated documentation:
- Backup locations
- Restore commands
- Emergency contacts
- Access credentials (encrypted)

### 3. Monitor Backup Size

```bash
# Check backup growth
du -sh /home/appuser/backups/*/*.gz | tail -10
```

Alert if backup size changes significantly.

### 4. Encrypt Sensitive Backups

```bash
# Encrypt backup with GPG
gpg --encrypt --recipient admin@yourdomain.com backup.sql

# Decrypt
gpg --decrypt backup.sql.gpg > backup.sql
```

### 5. Multiple Backup Locations

- Local: `/home/appuser/backups`
- Remote: `backup-server:/backups`
- Cloud: `s3://bucket/backups`

### 6. Backup Verification

```bash
# Add to backup script
pg_dump ... | tee backup.sql | psql -h testserver -d test_db
```

## Troubleshooting

### Backup Script Fails

```bash
# Check logs
tail -f /home/appuser/app/logs/backup.log

# Test manually
./deployment/scripts/backup.sh --verbose
```

### Restore Fails

```bash
# Check PostgreSQL logs
sudo tail -f /var/log/postgresql/postgresql-14-main.log

# Verify backup file
gunzip -t backup.sql.gz
```

### Disk Space Issues

```bash
# Check available space
df -h /home/appuser/backups

# Clean old backups
./deployment/scripts/cleanup_old_backups.sh --older-than 30
```

### Backup Taking Too Long

```bash
# Use parallel pg_dump
pg_dump -j 4 -F d -f backup_dir app_production

# Or use custom format
pg_dump -F c -f backup.dump app_production
```

## Quick Reference

```bash
# Create backup
./deployment/scripts/backup.sh

# Full backup (database + files)
./deployment/scripts/backup.sh --full

# List backups
./deployment/scripts/list_backups.sh

# Verify backup
./deployment/scripts/verify_backup.sh backup.sql.gz

# Restore backup
./deployment/scripts/restore_backup.sh backup.sql.gz

# Check backup status
./deployment/scripts/check_backups.sh

# Clean old backups
./deployment/scripts/cleanup_old_backups.sh --older-than 30

# Sync to S3
aws s3 sync /home/appuser/backups/ s3://bucket/backups/

# Download from S3
aws s3 cp s3://bucket/backups/backup.sql.gz .
```
