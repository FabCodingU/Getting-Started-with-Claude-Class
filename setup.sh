#!/bin/bash
#
# Quick Setup Script for Flask Territory Manager
# Run this to set up the application in one command
#

set -e

echo "=========================================="
echo "Flask Territory Manager - Quick Setup"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check Python version
echo -e "${BLUE}[1/8]${NC} Checking Python version..."
python3 --version || { echo "Python 3 not found!"; exit 1; }
echo -e "${GREEN}✓${NC} Python found"
echo ""

# Create virtual environment
echo -e "${BLUE}[2/8]${NC} Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
else
    echo -e "${YELLOW}→${NC} Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo -e "${BLUE}[3/8]${NC} Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓${NC} Virtual environment activated"
echo ""

# Install dependencies
echo -e "${BLUE}[4/8]${NC} Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}✓${NC} Dependencies installed"
echo ""

# Set up environment file
echo -e "${BLUE}[5/8]${NC} Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    echo "SECRET_KEY=$SECRET_KEY" >> .env
    echo "FLASK_ENV=development" >> .env
    echo -e "${GREEN}✓${NC} .env file created"
else
    echo -e "${YELLOW}→${NC} .env file already exists"
fi
echo ""

# Initialize database
echo -e "${BLUE}[6/8]${NC} Initializing database..."
if [ ! -d "migrations/versions" ]; then
    flask db init
    flask db migrate -m "Initial migration"
fi
flask db upgrade
echo -e "${GREEN}✓${NC} Database initialized"
echo ""

# Create admin user
echo -e "${BLUE}[7/8]${NC} Creating admin user..."
echo ""
echo "Please enter admin credentials:"
read -p "Admin Email [admin@example.com]: " admin_email
admin_email=${admin_email:-admin@example.com}

read -sp "Admin Password [admin123]: " admin_password
echo ""
admin_password=${admin_password:-admin123}

read -p "Admin Username [admin]: " admin_username
admin_username=${admin_username:-admin}
echo ""

# Create admin using Python script
python3 << EOF
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    existing = User.query.filter_by(email='$admin_email').first()
    if not existing:
        admin = User(
            email='$admin_email',
            username='$admin_username',
            password_hash=generate_password_hash('$admin_password'),
            role='admin',
            active=True,
            email_verified=True
        )
        db.session.add(admin)
        db.session.commit()
        print('✓ Admin user created')
    else:
        print('→ Admin user already exists')
EOF
echo ""

# Create uploads directory
echo -e "${BLUE}[8/8]${NC} Creating uploads directory..."
mkdir -p uploads
touch uploads/.gitkeep
echo -e "${GREEN}✓${NC} Uploads directory created"
echo ""

# Summary
echo "=========================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "To start the application:"
echo "  1. source venv/bin/activate"
echo "  2. flask run"
echo ""
echo "Or press F5 in VS Code to run with debugger"
echo ""
echo "Access the application at: http://localhost:5000"
echo "Admin login: $admin_email / [your password]"
echo ""
echo "Read VSCODE_SETUP.md for VS Code configuration"
echo ""
