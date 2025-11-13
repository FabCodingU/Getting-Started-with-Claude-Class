#!/usr/bin/env python3
"""
SQLite to PostgreSQL Migration Script

This script migrates data from SQLite to PostgreSQL database.
It handles schema creation and data transfer.

Usage:
    python migrate_sqlite_to_postgres.py \\
        --sqlite-db path/to/sqlite.db \\
        --postgres-url postgresql://user:pass@host/dbname \\
        --backup
"""

import argparse
import sqlite3
import sys
import os
from datetime import datetime
from urllib.parse import urlparse
import psycopg2
from psycopg2 import sql


class DatabaseMigrator:
    def __init__(self, sqlite_path, postgres_url, backup=True):
        self.sqlite_path = sqlite_path
        self.postgres_url = postgres_url
        self.backup = backup
        self.sqlite_conn = None
        self.postgres_conn = None

    def connect_sqlite(self):
        """Connect to SQLite database"""
        try:
            self.sqlite_conn = sqlite3.connect(self.sqlite_path)
            self.sqlite_conn.row_factory = sqlite3.Row
            print(f"✓ Connected to SQLite database: {self.sqlite_path}")
            return True
        except Exception as e:
            print(f"✗ Failed to connect to SQLite: {e}")
            return False

    def connect_postgres(self):
        """Connect to PostgreSQL database"""
        try:
            self.postgres_conn = psycopg2.connect(self.postgres_url)
            print(f"✓ Connected to PostgreSQL database")
            return True
        except Exception as e:
            print(f"✗ Failed to connect to PostgreSQL: {e}")
            return False

    def backup_sqlite(self):
        """Create backup of SQLite database"""
        if not self.backup:
            return True

        try:
            backup_name = f"{self.sqlite_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            import shutil
            shutil.copy2(self.sqlite_path, backup_name)
            print(f"✓ Created SQLite backup: {backup_name}")
            return True
        except Exception as e:
            print(f"✗ Failed to create backup: {e}")
            return False

    def get_sqlite_tables(self):
        """Get list of tables from SQLite database"""
        cursor = self.sqlite_conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            AND name NOT LIKE 'alembic_%'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        print(f"✓ Found {len(tables)} tables: {', '.join(tables)}")
        return tables

    def get_table_info(self, table_name):
        """Get column information for a table"""
        cursor = self.sqlite_conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        return columns

    def migrate_table(self, table_name):
        """Migrate data from SQLite table to PostgreSQL"""
        print(f"\nMigrating table: {table_name}")

        # Get column names
        columns = self.get_table_info(table_name)
        print(f"  Columns: {', '.join(columns)}")

        # Fetch data from SQLite
        sqlite_cursor = self.sqlite_conn.cursor()
        sqlite_cursor.execute(f"SELECT * FROM {table_name}")
        rows = sqlite_cursor.fetchall()
        print(f"  Found {len(rows)} rows")

        if len(rows) == 0:
            print(f"  ✓ Table {table_name} is empty, skipping")
            return True

        # Clear existing data in PostgreSQL table
        postgres_cursor = self.postgres_conn.cursor()
        try:
            postgres_cursor.execute(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE")
            print(f"  ✓ Cleared existing data in {table_name}")
        except Exception as e:
            print(f"  ! Warning: Could not truncate {table_name}: {e}")

        # Insert data into PostgreSQL
        placeholders = ','.join(['%s'] * len(columns))
        insert_query = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})"

        inserted = 0
        failed = 0

        for row in rows:
            try:
                # Convert Row object to tuple
                values = tuple(row)
                postgres_cursor.execute(insert_query, values)
                inserted += 1
            except Exception as e:
                failed += 1
                print(f"  ! Failed to insert row: {e}")
                if failed < 5:  # Show first 5 errors
                    print(f"    Data: {values[:3]}...")  # Show first 3 values

        self.postgres_conn.commit()
        print(f"  ✓ Inserted {inserted} rows ({failed} failed)")

        return True

    def update_sequences(self, table_name):
        """Update PostgreSQL sequences after data migration"""
        try:
            postgres_cursor = self.postgres_conn.cursor()

            # Get columns with sequences
            postgres_cursor.execute("""
                SELECT column_name, column_default
                FROM information_schema.columns
                WHERE table_name = %s
                AND column_default LIKE 'nextval%%'
            """, (table_name,))

            sequences = postgres_cursor.fetchall()

            for column_name, column_default in sequences:
                # Extract sequence name from default value
                seq_name = column_default.split("'")[1]

                # Update sequence to max value + 1
                update_query = f"""
                    SELECT setval('{seq_name}',
                        COALESCE((SELECT MAX({column_name}) FROM {table_name}), 1)
                    )
                """
                postgres_cursor.execute(update_query)
                self.postgres_conn.commit()
                print(f"  ✓ Updated sequence for {table_name}.{column_name}")

            return True
        except Exception as e:
            print(f"  ! Warning: Could not update sequences for {table_name}: {e}")
            return False

    def verify_migration(self, table_name):
        """Verify row counts match between databases"""
        # Count in SQLite
        sqlite_cursor = self.sqlite_conn.cursor()
        sqlite_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        sqlite_count = sqlite_cursor.fetchone()[0]

        # Count in PostgreSQL
        postgres_cursor = self.postgres_conn.cursor()
        postgres_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        postgres_count = postgres_cursor.fetchone()[0]

        match = "✓" if sqlite_count == postgres_count else "✗"
        print(f"  {match} Verification: SQLite={sqlite_count}, PostgreSQL={postgres_count}")

        return sqlite_count == postgres_count

    def migrate(self):
        """Perform complete migration"""
        print("=" * 60)
        print("SQLite to PostgreSQL Migration")
        print("=" * 60)

        # Connect to databases
        if not self.connect_sqlite():
            return False
        if not self.connect_postgres():
            return False

        # Backup SQLite
        if not self.backup_sqlite():
            return False

        # Get tables
        tables = self.get_sqlite_tables()

        # Migrate each table
        successful = []
        failed = []

        for table in tables:
            try:
                self.migrate_table(table)
                self.update_sequences(table)
                if self.verify_migration(table):
                    successful.append(table)
                else:
                    failed.append(table)
            except Exception as e:
                print(f"  ✗ Failed to migrate {table}: {e}")
                failed.append(table)

        # Summary
        print("\n" + "=" * 60)
        print("Migration Summary")
        print("=" * 60)
        print(f"Successful: {len(successful)} tables")
        if successful:
            print(f"  {', '.join(successful)}")
        print(f"Failed: {len(failed)} tables")
        if failed:
            print(f"  {', '.join(failed)}")

        # Close connections
        if self.sqlite_conn:
            self.sqlite_conn.close()
        if self.postgres_conn:
            self.postgres_conn.close()

        return len(failed) == 0


def main():
    parser = argparse.ArgumentParser(
        description='Migrate SQLite database to PostgreSQL'
    )
    parser.add_argument(
        '--sqlite-db',
        required=True,
        help='Path to SQLite database file'
    )
    parser.add_argument(
        '--postgres-url',
        required=True,
        help='PostgreSQL connection URL (postgresql://user:pass@host/dbname)'
    )
    parser.add_argument(
        '--backup',
        action='store_true',
        default=True,
        help='Create backup of SQLite database before migration'
    )
    parser.add_argument(
        '--no-backup',
        action='store_false',
        dest='backup',
        help='Skip backup creation'
    )

    args = parser.parse_args()

    # Validate SQLite file exists
    if not os.path.exists(args.sqlite_db):
        print(f"Error: SQLite database not found: {args.sqlite_db}")
        sys.exit(1)

    # Perform migration
    migrator = DatabaseMigrator(
        sqlite_path=args.sqlite_db,
        postgres_url=args.postgres_url,
        backup=args.backup
    )

    success = migrator.migrate()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
