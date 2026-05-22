# Territory Manager

A Flask web application for managing territories, user assignments, and web scraping operations.

## Features

- **User Authentication** - Secure login, registration, role-based access control
- **Territory Management** - Create, edit, view, and assign geographic territories
- **User Assignments** - Assign users to specific territories
- **Web Scraping** - Automated data collection for territories (framework ready)
- **Admin Dashboard** - Comprehensive admin panel for user and territory management
- **Responsive UI** - Bootstrap 5-based interface that works on all devices

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Getting-Started-with-Claude-Class
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

Required settings:
- `SECRET_KEY` - Generate with: `python -c "import secrets; print(secrets.token_hex(32))"`
- `DATABASE_URL` - Database connection string (defaults to SQLite)
- `MAIL_*` - Email configuration (for notifications)

### 4. Initialize Database

```bash
# Initialize database
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Or use the helper script
python deployment/scripts/init_database.py
```

### 5. Create Admin User

```bash
# Interactive admin creation
flask create-admin

# Or set in .env and run init script
# ADMIN_EMAIL=admin@example.com
# ADMIN_PASSWORD=secure-password
python deployment/scripts/init_database.py
```

### 6. Run the Application

```bash
# Development server
flask run

# Or
python app.py
```

Visit http://localhost:5000

## Project Structure

```
Getting-Started-with-Claude-Class/
├── app/                          # Main application package
│   ├── __init__.py              # App factory
│   ├── models.py                # Database models
│   ├── forms.py                 # WTForms
│   ├── utils.py                 # Utility functions
│   ├── routes/                  # Route blueprints
│   │   ├── auth.py             # Authentication routes
│   │   ├── main.py             # Main routes (dashboard)
│   │   ├── territories.py      # Territory management
│   │   └── admin.py            # Admin panel
│   ├── templates/              # Jinja2 templates
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── auth/               # Authentication templates
│   │   ├── territories/        # Territory templates
│   │   └── admin/              # Admin templates
│   └── static/                 # Static files (CSS, JS, images)
├── deployment/                  # Deployment infrastructure
│   ├── config/                 # Config files (Nginx, Gunicorn, etc.)
│   ├── scripts/                # Automation scripts
│   └── docs/                   # Deployment documentation
├── migrations/                  # Database migrations (Flask-Migrate)
├── instance/                    # Instance folder (SQLite DB, uploads)
├── tests/                       # Test suite
├── app.py                       # Application entry point
├── config.py                    # Configuration classes
├── requirements.txt             # Python dependencies
└── .env.example                 # Environment variables template
```

## Database Models

### User
- Email, username, password (hashed)
- Role (user/admin)
- Profile information
- Territory assignments

### Territory
- Name, description
- Geographic data (city, state, zip codes)
- Active/inactive status
- Scrape results

### Assignment
- Links users to territories
- Assignment metadata
- Active/inactive status

### ScrapeResult
- Stores web scraping data
- JSON data storage
- Status tracking

## Admin Features

Access admin panel at `/admin` (requires admin role):

- **Dashboard** - System statistics and recent activity
- **User Management** - Create, edit, activate/deactivate users
- **Territory Management** - Full CRUD operations
- **Assignments** - Assign users to territories
- **Scrape Results** - View all scraping operations

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest

# With coverage
pytest --cov=app tests/
```

### Database Migrations

```bash
# Create migration after model changes
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade

# Rollback migration
flask db downgrade
```

### Flask Shell

```bash
flask shell

# Access models directly
>>> user = User.query.first()
>>> territories = Territory.query.all()
```

## Production Deployment

See [`deployment/docs/TRADITIONAL_DEPLOYMENT.md`](deployment/docs/TRADITIONAL_DEPLOYMENT.md) for comprehensive deployment guide.

### Quick Production Setup

1. **Ubuntu 22.04 LTS Server**
2. **Install Dependencies** - PostgreSQL, Nginx, Python 3.10
3. **Configure Application** - Set production environment variables
4. **Set Up Database** - PostgreSQL instead of SQLite
5. **Configure Gunicorn** - 4 workers
6. **Set Up Nginx** - Reverse proxy with SSL
7. **Systemd Service** - Auto-start on boot
8. **Backups** - Automated daily backups

### Deployment Documentation

- [`TRADITIONAL_DEPLOYMENT.md`](deployment/docs/TRADITIONAL_DEPLOYMENT.md) - Full Ubuntu deployment
- [`DATABASE_MIGRATION.md`](deployment/docs/DATABASE_MIGRATION.md) - SQLite → PostgreSQL migration
- [`INITIAL_SETUP.md`](deployment/docs/INITIAL_SETUP.md) - First-time configuration
- [`BACKUP_RECOVERY.md`](deployment/docs/BACKUP_RECOVERY.md) - Backup strategies
- [`MONITORING.md`](deployment/docs/MONITORING.md) - Monitoring and alerts
- [`MAINTENANCE.md`](deployment/docs/MAINTENANCE.md) - Maintenance procedures

## API Endpoints

### Health Check
```
GET /health
```
Returns application health status (for monitoring)

### Authentication
```
GET  /login          - Login page
POST /login          - Submit login
GET  /register       - Registration page
POST /register       - Submit registration
GET  /logout         - Logout
```

### Main
```
GET /                - Home (redirects to dashboard)
GET /dashboard       - User dashboard
```

### Territories
```
GET  /territories              - List territories
GET  /territories/create       - Create territory form (admin)
POST /territories/create       - Submit new territory (admin)
GET  /territories/<id>         - View territory details
GET  /territories/<id>/edit    - Edit territory form (admin)
POST /territories/<id>/edit    - Update territory (admin)
POST /territories/<id>/delete  - Delete territory (admin)
```

### Admin
```
GET  /admin                    - Admin dashboard
GET  /admin/users              - List users
GET  /admin/users/create       - Create user
POST /admin/users/create       - Submit new user
GET  /admin/users/<id>/edit    - Edit user
POST /admin/users/<id>/edit    - Update user
GET  /admin/assignments        - List assignments
POST /admin/assignments/create - Create assignment
POST /admin/assignments/<id>/delete - Remove assignment
```

## Configuration

### Development Config
- SQLite database
- Debug mode enabled
- CSRF disabled for testing

### Production Config
- PostgreSQL database
- Debug mode disabled
- SSL cookies
- Security headers

## Security Features

- Password hashing (Werkzeug)
- CSRF protection (Flask-WTF)
- SQL injection protection (SQLAlchemy ORM)
- XSS protection (Jinja2 auto-escaping)
- Session security (secure cookies in production)
- Role-based access control
- Admin-only routes

## Technologies Used

- **Backend**: Flask 3.0, Python 3.10+
- **Database**: SQLite (dev), PostgreSQL (production)
- **ORM**: SQLAlchemy, Flask-SQLAlchemy
- **Migrations**: Flask-Migrate (Alembic)
- **Authentication**: Flask-Login, Werkzeug
- **Forms**: WTForms, Flask-WTF
- **Email**: Flask-Mail
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Web Scraping**: Requests, BeautifulSoup4
- **Production Server**: Gunicorn, Nginx

## Environment Variables

See [`.env.example`](.env.example) for all available configuration options.

## License

This project is licensed under the MIT License.

## Support

For deployment issues, consult the comprehensive documentation in `deployment/docs/`.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
