from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.models import db, Product, Category, Notification
from datetime import datetime, date

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/')
@login_required
def index():
    return render_template('inventory.html')

@inventory_bp.route('/api/products', methods=['GET'])
@login_required
def get_products():
    category_id = request.args.get('category_id', type=int)
    low_stock = request.args.get('low_stock', 'false').lower() == 'true'
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Product.query.filter_by(is_active=True)
    if category_id:
        query = query.filter_by(category_id=category_id)
    if low_stock:
        query = query.filter(Product.stock_quantity <= Product.min_stock_level)
    if search:
        query = query.filter(
            Product.name.ilike(f'%{search}%') | 
            Product.sku.ilike(f'%{search}%') |
            Product.barcode.ilike(f'%{search}%')
        )
    
    products = query.paginate(page=page, per_page=per_page)
    return jsonify({
        'products': [p.to_dict() for p in products.items],
        'total': products.total,
        'pages': products.pages
    })

@inventory_bp.route('/api/products/<int:product_id>', methods=['GET'])
@login_required
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())

@inventory_bp.route('/api/products', methods=['POST'])
@login_required
def create_product():
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    data = request.get_json()
    
    product = Product(
        name=data['name'],
        sku=data.get('sku'),
        barcode=data.get('barcode'),
        description=data.get('description', ''),
        category_id=data.get('category_id'),
        supplier_id=data.get('supplier_id'),
        purchase_price=data.get('purchase_price', 0),
        selling_price=data['selling_price'],
        mrp=data.get('mrp'),
        tax_rate=data.get('tax_rate', 18),
        stock_quantity=data.get('stock_quantity', 0),
        min_stock_level=data.get('min_stock_level', 10),
        unit=data.get('unit', 'piece'),
        expiry_date=datetime.strptime(data['expiry_date'], '%Y-%m-%d').date() if data.get('expiry_date') else None
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({'success': True, 'product': product.to_dict()}), 201

@inventory_bp.route('/api/products/<int:product_id>', methods=['PUT'])
@login_required
def update_product(product_id):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    
    for field in ['name', 'description', 'purchase_price', 'selling_price', 'mrp', 
                  'tax_rate', 'stock_quantity', 'min_stock_level', 'unit', 'category_id', 
                  'supplier_id', 'barcode', 'sku']:
        if field in data:
            setattr(product, field, data[field])
    
    if data.get('expiry_date'):
        product.expiry_date = datetime.strptime(data['expiry_date'], '%Y-%m-%d').date()
    
    product.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'product': product.to_dict()})

@inventory_bp.route('/api/products/<int:product_id>', methods=['DELETE'])
@login_required
def delete_product(product_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    product = Product.query.get_or_404(product_id)
    product.is_active = False
    db.session.commit()
    return jsonify({'success': True})

@inventory_bp.route('/api/products/<int:product_id>/stock', methods=['POST'])
@login_required
def update_stock(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    adjustment = data.get('adjustment', 0)
    product.stock_quantity += adjustment
    if product.stock_quantity < 0:
        product.stock_quantity = 0
    db.session.commit()
    return jsonify({'success': True, 'new_stock': product.stock_quantity})

@inventory_bp.route('/api/categories', methods=['GET'])
@login_required
def get_categories():
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories])

@inventory_bp.route('/api/categories', methods=['POST'])
@login_required
def create_category():
    data = request.get_json()
    cat = Category(name=data['name'], description=data.get('description', ''))
    db.session.add(cat)
    db.session.commit()
    return jsonify({'success': True, 'category': cat.to_dict()}), 201

@inventory_bp.route('/api/low-stock', methods=['GET'])
@login_required
def low_stock_alert():
    products = Product.query.filter(
        Product.stock_quantity <= Product.min_stock_level,
        Product.is_active == True
    ).all()
    return jsonify({'count': len(products), 'products': [p.to_dict() for p in products]})

@inventory_bp.route('/api/expiry-alert', methods=['GET'])
@login_required
def expiry_alert():
    from datetime import timedelta
    alert_date = date.today() + timedelta(days=30)
    products = Product.query.filter(
        Product.expiry_date != None,
        Product.expiry_date <= alert_date,
        Product.is_active == True
    ).all()
    return jsonify({'count': len(products), 'products': [p.to_dict() for p in products]})
