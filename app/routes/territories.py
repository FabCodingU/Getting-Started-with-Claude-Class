"""
Territory Management Routes
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app import db
from app.models import Territory, Assignment
from app.forms import TerritoryForm
from app.utils import admin_required

territories_bp = Blueprint('territories', __name__)


@territories_bp.route('/')
@login_required
def list():
    """List all territories"""
    page = request.args.get('page', 1, type=int)
    per_page = 20

    if current_user.is_admin():
        # Admins see all territories
        territories_query = Territory.query
    else:
        # Users see only their assigned territories
        assigned_territory_ids = [
            a.territory_id for a in
            Assignment.query.filter_by(user_id=current_user.id, active=True).all()
        ]
        territories_query = Territory.query.filter(Territory.id.in_(assigned_territory_ids))

    territories = territories_query.order_by(Territory.name).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('territories/list.html', territories=territories)


@territories_bp.route('/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create():
    """Create new territory"""
    form = TerritoryForm()

    if form.validate_on_submit():
        territory = Territory(
            name=form.name.data,
            description=form.description.data,
            zip_codes=form.zip_codes.data,
            city=form.city.data,
            state=form.state.data,
            active=form.active.data,
            notes=form.notes.data
        )

        db.session.add(territory)
        db.session.commit()

        flash(f'Territory "{territory.name}" created successfully!', 'success')
        return redirect(url_for('territories.view', id=territory.id))

    return render_template('territories/create.html', form=form)


@territories_bp.route('/<int:id>')
@login_required
def view(id):
    """View territory details"""
    territory = Territory.query.get_or_404(id)

    # Check permission (admins or assigned users)
    if not current_user.is_admin():
        assignment = Assignment.query.filter_by(
            user_id=current_user.id,
            territory_id=id,
            active=True
        ).first()
        if not assignment:
            abort(403)

    # Get assignments
    assignments = Assignment.query.filter_by(territory_id=id, active=True).all()

    # Get recent scrape results
    recent_scrapes = territory.scrape_results[:10]

    return render_template(
        'territories/view.html',
        territory=territory,
        assignments=assignments,
        recent_scrapes=recent_scrapes
    )


@territories_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    """Edit territory"""
    territory = Territory.query.get_or_404(id)
    form = TerritoryForm(obj=territory)

    if form.validate_on_submit():
        territory.name = form.name.data
        territory.description = form.description.data
        territory.zip_codes = form.zip_codes.data
        territory.city = form.city.data
        territory.state = form.state.data
        territory.active = form.active.data
        territory.notes = form.notes.data

        db.session.commit()

        flash(f'Territory "{territory.name}" updated successfully!', 'success')
        return redirect(url_for('territories.view', id=territory.id))

    return render_template('territories/edit.html', form=form, territory=territory)


@territories_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete(id):
    """Delete territory"""
    territory = Territory.query.get_or_404(id)

    db.session.delete(territory)
    db.session.commit()

    flash(f'Territory "{territory.name}" deleted successfully!', 'success')
    return redirect(url_for('territories.list'))
