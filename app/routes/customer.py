from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from app.models import db, Customer, Bill

customer_bp = Blueprint('customer', __name__)

@customer_bp.route('/')
@login_required
def index():
    return render_template('customers.html')

@customer_bp.route('/api/customers', methods=['GET'])
@login_required
def get_customers():
    search = request.args.get('search', '')
    phone = request.args.get('phone', '')
    page = request.args.get('page', 1, type=int)
    
    query = Customer.query
    if phone:
        customer = Customer.query.filter_by(phone=phone).first()
        return jsonify([customer.to_dict()] if customer else [])
    if search:
        query = query.filter(
            Customer.name.ilike(f'%{search}%') |
            Customer.phone.ilike(f'%{search}%') |
            Customer.email.ilike(f'%{search}%')
        )
    
    customers = query.paginate(page=page, per_page=20)
    return jsonify({
        'customers': [c.to_dict() for c in customers.items],
        'total': customers.total
    })

@customer_bp.route('/api/customers/<int:customer_id>', methods=['GET'])
@login_required
def get_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    data = customer.to_dict()
    data['recent_bills'] = [b.to_dict() for b in customer.bills[-5:]]
    return jsonify(data)

@customer_bp.route('/api/customers', methods=['POST'])
@login_required
def create_customer():
    data = request.get_json()
    if Customer.query.filter_by(phone=data.get('phone')).first():
        return jsonify({'error': 'Phone already registered'}), 400
    
    customer = Customer(
        name=data['name'],
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        address=data.get('address', ''),
        gst_number=data.get('gst_number', '')
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify({'success': True, 'customer': customer.to_dict()}), 201

@customer_bp.route('/api/customers/<int:customer_id>', methods=['PUT'])
@login_required
def update_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    data = request.get_json()
    for field in ['name', 'email', 'phone', 'address', 'gst_number']:
        if field in data:
            setattr(customer, field, data[field])
    db.session.commit()
    return jsonify({'success': True, 'customer': customer.to_dict()})

@customer_bp.route('/api/customers/<int:customer_id>/loyalty', methods=['POST'])
@login_required
def update_loyalty(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    data = request.get_json()
    action = data.get('action', 'add')
    points = float(data.get('points', 0))
    
    if action == 'redeem':
        if customer.loyalty_points < points:
            return jsonify({'error': 'Insufficient points'}), 400
        customer.loyalty_points -= points
    else:
        customer.loyalty_points += points
    
    db.session.commit()
    return jsonify({'success': True, 'loyalty_points': customer.loyalty_points})

@customer_bp.route('/api/customers/<int:customer_id>/history', methods=['GET'])
@login_required
def purchase_history(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    bills = Bill.query.filter_by(customer_id=customer_id).order_by(Bill.created_at.desc()).limit(20).all()
    return jsonify([b.to_dict() for b in bills])
