# Database Migration Guide

This guide covers database migrations using Flask-Migrate (Alembic), including SQLite to PostgreSQL migration.

## Table of Contents

- [Flask-Migrate Basics](#flask-migrate-basics)
- [Creating Migrations](#creating-migrations)
- [Running Migrations](#running-migrations)
- [SQLite to PostgreSQL Migration](#sqlite-to-postgresql-migration)
- [Rollback Procedures](#rollback-procedures)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## Flask-Migrate Basics

Flask-Migrate is a wrapper around Alembic that handles SQLAlchemy database migrations.

### Installation

```bash
pip install Flask-Migrate
```

### Initialize Migration Repository (First Time Only)

```bash
flask db init
```

This creates a `migrations/` directory in your project.

## Creating Migrations

### Auto-Generate Migration

After changing your models:

```bash
# Create migration with descriptive message
flask db migrate -m "Add territory assignment table"

# Review the generated migration file
# migrations/versions/xxxxx_add_territory_assignment_table.py
```

### Manual Migration

For complex changes, create an empty migration and edit manually:

```bash
flask db revision -m "Custom migration description"
```

Edit the generated file in `migrations/versions/`.

### Review Migration Before Applying

ALWAYS review migrations before running them:

```bash
# View current database version
flask db current

# View migration history
flask db history

# Show pending migrations
flask db show
```

## Running Migrations

### Apply Migrations

```bash
# Apply all pending migrations
flask db upgrade

# Upgrade to specific revision
flask db upgrade <revision>

# Upgrade one step at a time
flask db upgrade +1
```

### Pre-Migration Backup

ALWAYS backup before migrating:

```bash
# Run backup script
./deployment/scripts/backup.sh

# Or manual backup
pg_dump -U appuser -d app_production > backup_before_migration.sql
```

### Production Migration Steps

1. **Backup Database**
   ```bash
   ./deployment/scripts/backup.sh
   ```

2. **Enable Maintenance Mode** (optional)
   ```bash
   # Create maintenance page
   sudo mv /etc/nginx/sites-available/app /etc/nginx/sites-available/app.bak
   sudo cp /etc/nginx/sites-available/maintenance /etc/nginx/sites-available/app
   sudo systemctl reload nginx
   ```

3. **Stop Application**
   ```bash
   sudo systemctl stop app.service
   ```

4. **Run Migration**
   ```bash
   cd /home/appuser/app
   source venv/bin/activate
   flask db upgrade
   ```

5. **Verify Migration**
   ```bash
   flask db current
   psql -U appuser -d app_production -c "\dt"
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

8. **Disable Maintenance Mode**
   ```bash
   sudo mv /etc/nginx/sites-available/app.bak /etc/nginx/sites-available/app
   sudo systemctl reload nginx
   ```

## SQLite to PostgreSQL Migration

### Prerequisites

- SQLite database with existing data
- PostgreSQL server installed and running
- Empty PostgreSQL database created

### Migration Script

Use the provided migration script:

```bash
./deployment/scripts/migrate_sqlite_to_postgres.py
```

### Manual Migration Steps

#### 1. Export SQLite Data

```bash
sqlite3 instance/app.db .dump > sqlite_dump.sql
```

#### 2. Clean Dump File

Remove SQLite-specific commands:

```bash
sed -i '/BEGIN TRANSACTION;/d' sqlite_dump.sql
sed -i '/COMMIT;/d' sqlite_dump.sql
sed -i '/sqlite_sequence/d' sqlite_dump.sql
sed -i '/CREATE UNIQUE INDEX/d' sqlite_dump.sql
```

#### 3. Create PostgreSQL Database

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE app_production;
CREATE USER appuser WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE app_production TO appuser;
\q
```

#### 4. Apply Schema to PostgreSQL

```bash
cd /home/appuser/app
source venv/bin/activate

# Update DATABASE_URL in .env
export DATABASE_URL=postgresql://appuser:secure_password@localhost/app_production

# Run migrations to create schema
flask db upgrade
```

#### 5. Export SQLite Data to CSV

Create export script `export_data.py`:

```python
import sqlite3
import csv
import os

def export_table(db_path, table_name, output_dir):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get column names
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]

    # Export data
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()

    # Write to CSV
    with open(f"{output_dir}/{table_name}.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    conn.close()
    print(f"Exported {len(rows)} rows from {table_name}")

# Export all tables
tables = ['users', 'territories', 'assignments', 'scrape_results']
for table in tables:
    export_table('instance/app.db', table, 'data_export')
```

Run export:

```bash
mkdir data_export
python export_data.py
```

#### 6. Import Data to PostgreSQL

Create import script `import_data.py`:

```python
import psycopg2
import csv
import os

def import_table(db_params, table_name, csv_file):
    conn = psycopg2.connect(**db_params)
    cursor = conn.cursor()

    with open(csv_file, 'r') as f:
        reader = csv.reader(f)
        columns = next(reader)

        for row in reader:
            placeholders = ','.join(['%s'] * len(row))
            query = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})"
            cursor.execute(query, row)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"Imported data into {table_name}")

# Database connection
db_params = {
    'dbname': 'app_production',
    'user': 'appuser',
    'password': 'secure_password',
    'host': 'localhost'
}

# Import all tables
tables = ['users', 'territories', 'assignments', 'scrape_results']
for table in tables:
    import_table(db_params, table, f'data_export/{table}.csv')
```

Run import:

```bash
python import_data.py
```

#### 7. Verify Data

```bash
psql -U appuser -d app_production
```

```sql
-- Check row counts
SELECT 'users' as table_name, COUNT(*) FROM users
UNION ALL
SELECT 'territories', COUNT(*) FROM territories
UNION ALL
SELECT 'assignments', COUNT(*) FROM assignments
UNION ALL
SELECT 'scrape_results', COUNT(*) FROM scrape_results;

-- Verify sample data
SELECT * FROM users LIMIT 5;
SELECT * FROM territories LIMIT 5;
```

#### 8. Update Sequences

PostgreSQL sequences may need resetting:

```sql
-- Reset sequences to max ID + 1
SELECT setval('users_id_seq', (SELECT MAX(id) FROM users));
SELECT setval('territories_id_seq', (SELECT MAX(id) FROM territories));
SELECT setval('assignments_id_seq', (SELECT MAX(id) FROM assignments));
SELECT setval('scrape_results_id_seq', (SELECT MAX(id) FROM scrape_results));
```

#### 9. Update Application Configuration

```bash
# Update .env file
nano /home/appuser/app/.env
```

Change:
```bash
DATABASE_URL=postgresql://appuser:secure_password@localhost/app_production
```

#### 10. Test Application

```bash
sudo systemctl restart app.service
curl https://yourdomain.com/health
```

### Using the Automated Script

Run the provided automated migration script:

```bash
./deployment/scripts/migrate_sqlite_to_postgres.py \
    --sqlite-db instance/app.db \
    --postgres-url postgresql://appuser:secure_password@localhost/app_production \
    --backup
```

## Rollback Procedures

### Rollback to Previous Version

```bash
# View current version
flask db current

# View history
flask db history

# Downgrade one version
flask db downgrade -1

# Downgrade to specific revision
flask db downgrade <revision>

# Rollback all migrations
flask db downgrade base
```

### Restore from Backup

If migration fails catastrophically:

```bash
# Stop application
sudo systemctl stop app.service

# Drop and recreate database
sudo -u postgres psql
```

```sql
DROP DATABASE app_production;
CREATE DATABASE app_production;
GRANT ALL PRIVILEGES ON DATABASE app_production TO appuser;
\q
```

```bash
# Restore from backup
psql -U appuser -d app_production < /home/appuser/backups/backup_YYYYMMDD_HHMMSS.sql

# Verify restoration
psql -U appuser -d app_production -c "SELECT COUNT(*) FROM users;"

# Start application
sudo systemctl start app.service
```

### Rollback Procedure Document

Before each migration, document the rollback:

1. Current database version
2. Backup file location
3. Migration description
4. Expected changes
5. Rollback command

Example:
```
Migration Date: 2024-01-15 14:30
Current Version: a1b2c3d4e5f6
New Version: b2c3d4e5f6g7
Description: Add territory assignment table
Backup File: /home/appuser/backups/backup_20240115_143000.sql
Rollback Command: flask db downgrade a1b2c3d4e5f6
```

## Best Practices

### 1. Always Backup Before Migrating

```bash
# Automated in migration workflow
./deployment/scripts/pre_migration_backup.sh
```

### 2. Test Migrations in Staging First

```bash
# On staging server
flask db upgrade
# Test application thoroughly
# Then apply to production
```

### 3. Use Descriptive Migration Messages

```bash
# Good
flask db migrate -m "Add email verification to users table"

# Bad
flask db migrate -m "Update"
```

### 4. Review Auto-Generated Migrations

Alembic doesn't always detect all changes. Review and edit:

```bash
flask db migrate -m "Description"
# Edit migrations/versions/xxxxx_description.py
# Verify upgrade() and downgrade() functions
```

### 5. Handle Data Migrations Separately

For data migrations, create custom migration:

```python
"""Add default values for existing records"""

from alembic import op
import sqlalchemy as sa

def upgrade():
    # Schema changes
    op.add_column('territories', sa.Column('priority', sa.Integer(), nullable=True))

    # Data migration
    op.execute("UPDATE territories SET priority = 0 WHERE priority IS NULL")

    # Make column non-nullable
    op.alter_column('territories', 'priority', nullable=False)

def downgrade():
    op.drop_column('territories', 'priority')
```

### 6. Test Rollback Procedures

```bash
# On staging
flask db upgrade
flask db downgrade -1
flask db upgrade
# Verify data integrity
```

### 7. Document Complex Migrations

Add comments in migration files:

```python
def upgrade():
    """
    This migration:
    1. Adds email_verified column
    2. Creates verification_tokens table
    3. Migrates existing users to verified status

    Data considerations:
    - Existing users will be marked as verified
    - New users will require verification
    """
    # Migration code...
```

## Troubleshooting

### Migration Fails with Constraint Error

```bash
# Check for conflicting data
psql -U appuser -d app_production

# Find duplicates
SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1;

# Fix data issues before migrating
```

### Alembic Version Mismatch

```bash
# Reset alembic version
flask db stamp head

# Or stamp to specific version
flask db stamp <revision>
```

### Migration Hangs

```bash
# Check for locks
psql -U appuser -d app_production -c "SELECT * FROM pg_locks WHERE NOT granted;"

# Kill blocking queries
psql -U appuser -d app_production -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'active';"
```

### Can't Downgrade Migration

Some operations can't be reversed automatically. Edit migration:

```python
def downgrade():
    # Original auto-generated (fails)
    # op.drop_column('territories', 'complex_column')

    # Manual implementation
    op.add_column('territories', sa.Column('complex_column', sa.JSON(), nullable=True))
    op.execute("UPDATE territories SET complex_column = '{}'")
```

### Foreign Key Constraint Errors

```bash
# Disable foreign key checks temporarily (use with caution)
psql -U appuser -d app_production -c "SET CONSTRAINTS ALL DEFERRED;"

# Run migration
flask db upgrade

# Re-enable
psql -U appuser -d app_production -c "SET CONSTRAINTS ALL IMMEDIATE;"
```

## Migration Checklist

Before running migrations in production:

- [ ] Backup database completed
- [ ] Migration tested in staging environment
- [ ] Migration files reviewed
- [ ] Rollback procedure documented
- [ ] Downtime window scheduled (if needed)
- [ ] Team notified
- [ ] Application stopped (if required)
- [ ] Migration executed
- [ ] Database verified
- [ ] Application restarted
- [ ] Smoke tests passed
- [ ] Monitoring checked

## Useful Commands

```bash
# Check migration status
flask db current
flask db history
flask db show

# Create migration
flask db migrate -m "Description"
flask db revision -m "Empty migration"

# Apply migration
flask db upgrade
flask db upgrade <revision>
flask db upgrade +1

# Rollback
flask db downgrade -1
flask db downgrade <revision>
flask db downgrade base

# Reset to specific version
flask db stamp <revision>

# Generate SQL script without applying
flask db upgrade --sql

# Merge multiple heads
flask db merge -m "Merge heads" <rev1> <rev2>
```

## Additional Resources

- Flask-Migrate documentation: https://flask-migrate.readthedocs.io/
- Alembic documentation: https://alembic.sqlalchemy.org/
- PostgreSQL documentation: https://www.postgresql.org/docs/
