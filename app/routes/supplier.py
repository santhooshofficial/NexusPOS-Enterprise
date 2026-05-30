from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.models import db, Supplier, PurchaseOrder, PurchaseOrderItem, Product
from datetime import datetime

supplier_bp = Blueprint('supplier', __name__)

@supplier_bp.route('/')
@login_required
def index():
    return render_template('suppliers.html')

@supplier_bp.route('/api/suppliers', methods=['GET'])
@login_required
def get_suppliers():
    suppliers = Supplier.query.filter_by(is_active=True).all()
    return jsonify([s.to_dict() for s in suppliers])

@supplier_bp.route('/api/suppliers', methods=['POST'])
@login_required
def create_supplier():
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    data = request.get_json()
    supplier = Supplier(
        name=data['name'],
        contact_person=data.get('contact_person', ''),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        address=data.get('address', ''),
        gst_number=data.get('gst_number', ''),
        payment_terms=data.get('payment_terms', '')
    )
    db.session.add(supplier)
    db.session.commit()
    return jsonify({'success': True, 'supplier': supplier.to_dict()}), 201

@supplier_bp.route('/api/suppliers/<int:supplier_id>', methods=['PUT'])
@login_required
def update_supplier(supplier_id):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    supplier = Supplier.query.get_or_404(supplier_id)
    data = request.get_json()
    for field in ['name', 'contact_person', 'email', 'phone', 'address', 'gst_number', 'payment_terms']:
        if field in data:
            setattr(supplier, field, data[field])
    db.session.commit()
    return jsonify({'success': True, 'supplier': supplier.to_dict()})

@supplier_bp.route('/api/purchase-orders', methods=['GET'])
@login_required
def get_purchase_orders():
    orders = PurchaseOrder.query.order_by(PurchaseOrder.created_at.desc()).limit(50).all()
    return jsonify([o.to_dict() for o in orders])

@supplier_bp.route('/api/purchase-orders', methods=['POST'])
@login_required
def create_purchase_order():
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    data = request.get_json()
    
    po_number = f"PO{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    po = PurchaseOrder(
        po_number=po_number,
        supplier_id=data['supplier_id'],
        notes=data.get('notes', ''),
        expected_date=datetime.strptime(data['expected_date'], '%Y-%m-%d').date() if data.get('expected_date') else None
    )
    
    total = 0
    for item_data in data.get('items', []):
        item = PurchaseOrderItem(
            product_id=item_data['product_id'],
            quantity=item_data['quantity'],
            unit_price=item_data['unit_price'],
            total_price=item_data['quantity'] * item_data['unit_price']
        )
        total += item.total_price
        po.items.append(item)
    
    po.total_amount = total
    db.session.add(po)
    db.session.commit()
    return jsonify({'success': True, 'po': po.to_dict()}), 201

@supplier_bp.route('/api/purchase-orders/<int:po_id>/receive', methods=['POST'])
@login_required
def receive_purchase_order(po_id):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    po = PurchaseOrder.query.get_or_404(po_id)
    if po.status == 'received':
        return jsonify({'error': 'Already received'}), 400
    
    for item in po.items:
        product = Product.query.get(item.product_id)
        if product:
            product.stock_quantity += item.quantity
    
    po.status = 'received'
    po.received_date = datetime.utcnow().date()
    db.session.commit()
    return jsonify({'success': True})
