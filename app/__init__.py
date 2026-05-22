"""
Flask Application Factory
"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()
mail = Mail()


def create_app(config_name=None):
    """Create and configure Flask application"""

    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)

    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # Import models
    from app import models

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.territories import territories_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(territories_bp, url_prefix='/territories')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    # Create upload folder
    upload_folder = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)

    # Create instance folder for SQLite
    if not os.path.exists('instance'):
        os.makedirs('instance')

    # Context processor for templates
    @app.context_processor
    def inject_app_name():
        return {'app_name': app.config['APP_NAME']}

    # Health check endpoint
    @app.route('/health')
    def health():
        """Health check endpoint for monitoring"""
        from datetime import datetime
        try:
            # Test database connection
            db.session.execute('SELECT 1')
            db_status = 'connected'
        except Exception as e:
            db_status = f'error: {str(e)}'

        return {
            'status': 'healthy' if db_status == 'connected' else 'unhealthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': db_status,
            'app': app.config['APP_NAME']
        }

    return app
