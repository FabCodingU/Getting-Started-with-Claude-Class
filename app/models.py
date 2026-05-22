"""
Database Models
"""
from datetime import datetime
from flask_login import UserMixin
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """User model for authentication and territory assignment"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # User information
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    phone = db.Column(db.String(20))

    # Role and status
    role = db.Column(db.String(20), default='user')  # user, admin
    active = db.Column(db.Boolean, default=True)
    email_verified = db.Column(db.Boolean, default=False)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    assignments = db.relationship('Assignment', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.email}>'

    @property
    def full_name(self):
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        return self.username

    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'


class Territory(db.Model):
    """Territory model for geographic areas"""
    __tablename__ = 'territories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)

    # Geographic data
    zip_codes = db.Column(db.String(500))  # Comma-separated zip codes
    city = db.Column(db.String(100))
    state = db.Column(db.String(2))

    # Status
    active = db.Column(db.Boolean, default=True)

    # Metadata
    notes = db.Column(db.Text)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    assignments = db.relationship('Assignment', back_populates='territory', cascade='all, delete-orphan')
    scrape_results = db.relationship('ScrapeResult', back_populates='territory', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Territory {self.name}>'

    @property
    def zip_code_list(self):
        """Get zip codes as a list"""
        if self.zip_codes:
            return [z.strip() for z in self.zip_codes.split(',') if z.strip()]
        return []

    @property
    def assigned_users(self):
        """Get list of assigned users"""
        return [assignment.user for assignment in self.assignments]


class Assignment(db.Model):
    """Assignment model linking users to territories"""
    __tablename__ = 'assignments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    territory_id = db.Column(db.Integer, db.ForeignKey('territories.id'), nullable=False)

    # Assignment details
    assigned_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Status
    active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)

    # Relationships
    user = db.relationship('User', foreign_keys=[user_id], back_populates='assignments')
    territory = db.relationship('Territory', back_populates='assignments')
    assigner = db.relationship('User', foreign_keys=[assigned_by])

    # Unique constraint: one active assignment per user-territory pair
    __table_args__ = (
        db.UniqueConstraint('user_id', 'territory_id', 'active', name='unique_active_assignment'),
    )

    def __repr__(self):
        return f'<Assignment User:{self.user_id} Territory:{self.territory_id}>'


class ScrapeResult(db.Model):
    """Scrape result model for storing web scraping data"""
    __tablename__ = 'scrape_results'

    id = db.Column(db.Integer, primary_key=True)
    territory_id = db.Column(db.Integer, db.ForeignKey('territories.id'), nullable=False)

    # Scrape metadata
    url = db.Column(db.String(500))
    source = db.Column(db.String(100))  # Source website/API
    scrape_type = db.Column(db.String(50))  # Type of data scraped

    # Data
    data = db.Column(db.JSON)  # JSON data from scrape
    raw_html = db.Column(db.Text)  # Raw HTML (optional)

    # Status
    status = db.Column(db.String(20), default='success')  # success, failed, partial
    error_message = db.Column(db.Text)

    # Timestamps
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    territory = db.relationship('Territory', back_populates='scrape_results')

    def __repr__(self):
        return f'<ScrapeResult {self.id} Territory:{self.territory_id}>'

    @property
    def is_successful(self):
        """Check if scrape was successful"""
        return self.status == 'success'


class ScrapeLog(db.Model):
    """Scrape log model for tracking scraping operations"""
    __tablename__ = 'scrape_logs'

    id = db.Column(db.Integer, primary_key=True)

    # Operation details
    operation_type = db.Column(db.String(50))  # manual, scheduled, test
    territories_count = db.Column(db.Integer, default=0)
    success_count = db.Column(db.Integer, default=0)
    failed_count = db.Column(db.Integer, default=0)

    # Timing
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    duration_seconds = db.Column(db.Integer)

    # Status
    status = db.Column(db.String(20))  # running, completed, failed
    error_message = db.Column(db.Text)

    # Metadata
    triggered_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    notes = db.Column(db.Text)

    def __repr__(self):
        return f'<ScrapeLog {self.id} {self.status}>'
