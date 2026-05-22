"""
Flask Application Entry Point
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app import create_app, db
from app.models import User, Territory, Assignment, ScrapeResult, ScrapeLog

# Create application
app = create_app()


@app.shell_context_processor
def make_shell_context():
    """Make database models available in Flask shell"""
    return {
        'db': db,
        'User': User,
        'Territory': Territory,
        'Assignment': Assignment,
        'ScrapeResult': ScrapeResult,
        'ScrapeLog': ScrapeLog
    }


@app.cli.command()
def init_db():
    """Initialize the database"""
    db.create_all()
    print('Database initialized!')


@app.cli.command()
def create_admin():
    """Create an admin user"""
    from werkzeug.security import generate_password_hash

    email = input('Admin email: ')
    password = input('Admin password: ')
    username = input('Admin username (default: admin): ') or 'admin'

    # Check if user exists
    existing = User.query.filter_by(email=email).first()
    if existing:
        print(f'User with email {email} already exists!')
        return

    admin = User(
        email=email,
        username=username,
        password_hash=generate_password_hash(password),
        role='admin',
        active=True,
        email_verified=True
    )

    db.session.add(admin)
    db.session.commit()

    print(f'Admin user created: {email}')


if __name__ == '__main__':
    app.run(debug=True)
