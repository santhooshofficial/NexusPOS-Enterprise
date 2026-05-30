from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import Product, Bill, Customer, Notification

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    return render_template('dashboard.html')

@dashboard_bp.route('/api/notifications')
@login_required
def notifications():
    from flask import jsonify
    notifs = Notification.query.filter_by(is_read=False).order_by(Notification.created_at.desc()).limit(20).all()
    return jsonify([n.to_dict() for n in notifs])

@dashboard_bp.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_read(notif_id):
    from flask import jsonify
    from app import db
    notif = Notification.query.get_or_404(notif_id)
    notif.is_read = True
    db.session.commit()
    return jsonify({'success': True})
