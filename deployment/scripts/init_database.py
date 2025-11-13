#!/usr/bin/env python3
"""
Database Initialization Script

This script initializes the database with:
- Schema (via Flask-Migrate)
- Sample territories
- Admin user
- Initial configuration

Usage:
    python init_database.py [--skip-seed] [--skip-admin]
"""

import argparse
import os
import sys
from datetime import datetime
from getpass import getpass

# Add parent directory to path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))


def initialize_database(skip_seed=False, skip_admin=False):
    """Initialize database with schema and seed data"""

    try:
        from app import create_app, db
        from app.models import User, Territory
        from werkzeug.security import generate_password_hash
    except ImportError as e:
        print(f"✗ Error importing application: {e}")
        print("Make sure you're running this from the application directory")
        sys.exit(1)

    print("=" * 60)
    print("Database Initialization")
    print("=" * 60)

    # Create application context
    app = create_app()

    with app.app_context():
        # Step 1: Create tables
        print("\n1. Creating database schema...")
        try:
            db.create_all()
            print("✓ Database schema created successfully")
        except Exception as e:
            print(f"✗ Failed to create schema: {e}")
            return False

        # Step 2: Seed territories (if not skipped)
        if not skip_seed:
            print("\n2. Creating sample territories...")
            territories_data = [
                {
                    'name': 'Territory A - Downtown',
                    'description': 'Downtown commercial district',
                    'zip_codes': '10001,10002,10003',
                    'active': True
                },
                {
                    'name': 'Territory B - Suburbs',
                    'description': 'Suburban residential area',
                    'zip_codes': '20001,20002,20003',
                    'active': True
                },
                {
                    'name': 'Territory C - Industrial',
                    'description': 'Industrial and warehouse zone',
                    'zip_codes': '30001,30002',
                    'active': True
                },
                {
                    'name': 'Territory D - Test (Inactive)',
                    'description': 'Test territory for development',
                    'zip_codes': '99999',
                    'active': False
                }
            ]

            created_territories = 0
            for territory_data in territories_data:
                # Check if territory already exists
                existing = Territory.query.filter_by(name=territory_data['name']).first()
                if existing:
                    print(f"  - Territory '{territory_data['name']}' already exists, skipping")
                    continue

                territory = Territory(**territory_data)
                db.session.add(territory)
                created_territories += 1
                print(f"  ✓ Created territory: {territory_data['name']}")

            try:
                db.session.commit()
                print(f"✓ Created {created_territories} sample territories")
            except Exception as e:
                db.session.rollback()
                print(f"✗ Failed to create territories: {e}")
                return False
        else:
            print("\n2. Skipping sample territories (--skip-seed)")

        # Step 3: Create admin user (if not skipped)
        if not skip_admin:
            print("\n3. Creating admin user...")

            # Check if admin already exists
            admin_email = os.getenv('ADMIN_EMAIL', 'admin@example.com')
            existing_admin = User.query.filter_by(email=admin_email).first()

            if existing_admin:
                print(f"  ! Admin user '{admin_email}' already exists")
                response = input("  Update password? (y/n): ").lower()
                if response == 'y':
                    password = getpass("  Enter new admin password: ")
                    password_confirm = getpass("  Confirm password: ")

                    if password != password_confirm:
                        print("  ✗ Passwords don't match")
                        return False

                    existing_admin.password_hash = generate_password_hash(password)
                    db.session.commit()
                    print("  ✓ Admin password updated")
            else:
                # Get admin credentials from environment or prompt
                admin_password = os.getenv('ADMIN_PASSWORD')

                if not admin_password:
                    print(f"  Creating admin user: {admin_email}")
                    admin_password = getpass("  Enter admin password: ")
                    password_confirm = getpass("  Confirm password: ")

                    if admin_password != password_confirm:
                        print("  ✗ Passwords don't match")
                        return False

                # Create admin user
                admin = User(
                    email=admin_email,
                    username='admin',
                    password_hash=generate_password_hash(admin_password),
                    role='admin',
                    active=True,
                    email_verified=True,
                    created_at=datetime.utcnow()
                )

                try:
                    db.session.add(admin)
                    db.session.commit()
                    print(f"✓ Admin user created: {admin_email}")
                except Exception as e:
                    db.session.rollback()
                    print(f"✗ Failed to create admin user: {e}")
                    return False
        else:
            print("\n3. Skipping admin user creation (--skip-admin)")

        # Step 4: Verify database
        print("\n4. Verifying database...")
        user_count = User.query.count()
        territory_count = Territory.query.count()
        print(f"  Users: {user_count}")
        print(f"  Territories: {territory_count}")

        if user_count > 0 and territory_count > 0:
            print("✓ Database verification passed")
        else:
            print("! Warning: Database may not be properly initialized")

        # Step 5: Display summary
        print("\n" + "=" * 60)
        print("Database Initialization Complete")
        print("=" * 60)
        print(f"Users: {user_count}")
        print(f"Territories: {territory_count}")
        print("")
        print("Next steps:")
        print("  1. Test the application: python app.py")
        print("  2. Test admin login with the credentials above")
        print("  3. Configure email settings in .env")
        print("  4. Run system checks: python deployment/scripts/system_check.py")
        print("")

        return True


def main():
    parser = argparse.ArgumentParser(
        description='Initialize database with schema and seed data'
    )
    parser.add_argument(
        '--skip-seed',
        action='store_true',
        help='Skip creating sample territories'
    )
    parser.add_argument(
        '--skip-admin',
        action='store_true',
        help='Skip creating admin user'
    )

    args = parser.parse_args()

    success = initialize_database(
        skip_seed=args.skip_seed,
        skip_admin=args.skip_admin
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
