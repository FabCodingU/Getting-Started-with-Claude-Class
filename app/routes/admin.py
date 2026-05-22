"""
Admin Routes
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash

from app import db
from app.models import User, Territory, Assignment, ScrapeResult, ScrapeLog
from app.forms import UserForm, AssignmentForm
from app.utils import admin_required

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    """Admin dashboard"""
    stats = {
        'total_users': User.query.count(),
        'active_users': User.query.filter_by(active=True).count(),
        'total_territories': Territory.query.count(),
        'active_territories': Territory.query.filter_by(active=True).count(),
        'total_assignments': Assignment.query.filter_by(active=True).count(),
        'total_scrapes': ScrapeResult.query.count(),
        'successful_scrapes': ScrapeResult.query.filter_by(status='success').count()
    }

    # Recent activity
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_scrapes = ScrapeResult.query.order_by(ScrapeResult.scraped_at.desc()).limit(10).all()
    recent_logs = ScrapeLog.query.order_by(ScrapeLog.started_at.desc()).limit(5).all()

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        recent_users=recent_users,
        recent_scrapes=recent_scrapes,
        recent_logs=recent_logs
    )


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """List all users"""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/users.html', users=users)


@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_user():
    """Create new user"""
    form = UserForm()

    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            username=form.username.data,
            password_hash=generate_password_hash(form.password.data),
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role=form.role.data,
            active=form.active.data
        )

        db.session.add(user)
        db.session.commit()

        flash(f'User "{user.email}" created successfully!', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/create_user.html', form=form)


@admin_bp.route('/users/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(id):
    """Edit user"""
    user = User.query.get_or_404(id)
    form = UserForm(obj=user)

    # Don't require password for editing
    form.password.validators = []

    if form.validate_on_submit():
        user.email = form.email.data
        user.username = form.username.data
        if form.password.data:
            user.password_hash = generate_password_hash(form.password.data)
        user.first_name = form.first_name.data
        user.last_name = form.last_name.data
        user.role = form.role.data
        user.active = form.active.data

        db.session.commit()

        flash(f'User "{user.email}" updated successfully!', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/edit_user.html', form=form, user=user)


@admin_bp.route('/assignments')
@login_required
@admin_required
def assignments():
    """List all assignments"""
    page = request.args.get('page', 1, type=int)
    assignments_query = Assignment.query.filter_by(active=True).order_by(
        Assignment.assigned_at.desc()
    )
    assignments_list = assignments_query.paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/assignments.html', assignments=assignments_list)


@admin_bp.route('/assignments/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_assignment():
    """Create new assignment"""
    form = AssignmentForm()

    if form.validate_on_submit():
        # Check if assignment already exists
        existing = Assignment.query.filter_by(
            user_id=form.user.data.id,
            territory_id=form.territory.data.id,
            active=True
        ).first()

        if existing:
            flash('This user is already assigned to this territory.', 'warning')
            return redirect(url_for('admin.assignments'))

        assignment = Assignment(
            user_id=form.user.data.id,
            territory_id=form.territory.data.id,
            assigned_by=current_user.id,
            notes=form.notes.data
        )

        db.session.add(assignment)
        db.session.commit()

        flash('Assignment created successfully!', 'success')
        return redirect(url_for('admin.assignments'))

    return render_template('admin/create_assignment.html', form=form)


@admin_bp.route('/assignments/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_assignment(id):
    """Delete/deactivate assignment"""
    assignment = Assignment.query.get_or_404(id)
    assignment.active = False
    db.session.commit()

    flash('Assignment removed successfully!', 'success')
    return redirect(url_for('admin.assignments'))
