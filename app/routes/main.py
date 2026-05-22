"""
Main Routes
"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

from app.models import Territory, Assignment, ScrapeResult

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    # Get user's assigned territories
    assignments = Assignment.query.filter_by(
        user_id=current_user.id,
        active=True
    ).all()

    # Get recent scrape results for user's territories
    territory_ids = [a.territory_id for a in assignments]
    recent_scrapes = ScrapeResult.query.filter(
        ScrapeResult.territory_id.in_(territory_ids)
    ).order_by(ScrapeResult.scraped_at.desc()).limit(10).all() if territory_ids else []

    stats = {
        'total_territories': len(assignments),
        'active_territories': len([a for a in assignments if a.territory.active]),
        'recent_scrapes': len(recent_scrapes),
        'successful_scrapes': len([s for s in recent_scrapes if s.is_successful])
    }

    return render_template(
        'dashboard.html',
        assignments=assignments,
        recent_scrapes=recent_scrapes,
        stats=stats
    )
