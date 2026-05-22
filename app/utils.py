"""
Utility functions and decorators
"""
from functools import wraps
from flask import abort
from flask_login import current_user


def admin_required(f):
    """
    Decorator to require admin role for a route
    Usage: @admin_required
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)  # Forbidden
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def format_datetime(dt, format='%Y-%m-%d %H:%M:%S'):
    """Format datetime object"""
    if dt:
        return dt.strftime(format)
    return ''


def truncate_text(text, length=100, suffix='...'):
    """Truncate text to specified length"""
    if text and len(text) > length:
        return text[:length].rstrip() + suffix
    return text
