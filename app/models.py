from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='staff')  # admin, manager, staff
    full_name = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'full_name': self.full_name,
            'is_active': self.is_active
        }

class Store(db.Model):
    __tablename__ = 'stores'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.Text)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    gst_number = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    users = db.relationship('User', backref='store', lazy=True)

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text)
    products = db.relationship('Product', backref='category', lazy=True)
    
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'description': self.description}

class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    contact_person = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    gst_number = db.Column(db.String(50))
    payment_terms = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    products = db.relationship('Product', backref='supplier', lazy=True)
    purchase_orders = db.relationship('PurchaseOrder', backref='supplier', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'contact_person': self.contact_person,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'gst_number': self.gst_number
        }

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    sku = db.Column(db.String(50), unique=True)
    barcode = db.Column(db.String(100), unique=True)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    purchase_price = db.Column(db.Float, default=0.0)
    selling_price = db.Column(db.Float, nullable=False)
    mrp = db.Column(db.Float)
    tax_type = db.Column(db.String(10), default='GST')  # GST, IGST, None
    tax_rate = db.Column(db.Float, default=18.0)
    stock_quantity = db.Column(db.Integer, default=0)
    min_stock_level = db.Column(db.Integer, default=10)
    unit = db.Column(db.String(20), default='piece')
    expiry_date = db.Column(db.Date)
    image_url = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.min_stock_level
    
    @property
    def profit_margin(self):
        if self.purchase_price and self.purchase_price > 0:
            return ((self.selling_price - self.purchase_price) / self.purchase_price) * 100
        return 0
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'sku': self.sku,
            'barcode': self.barcode,
            'description': self.description,
            'category_id': self.category_id,
            'category': self.category.name if self.category else None,
            'supplier_id': self.supplier_id,
            'purchase_price': self.purchase_price,
            'selling_price': self.selling_price,
            'mrp': self.mrp,
            'tax_type': self.tax_type,
            'tax_rate': self.tax_rate,
            'stock_quantity': self.stock_quantity,
            'min_stock_level': self.min_stock_level,
            'unit': self.unit,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'is_low_stock': self.is_low_stock,
            'profit_margin': round(self.profit_margin, 2),
            'is_active': self.is_active
        }

class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20), unique=True)
    address = db.Column(db.Text)
    gst_number = db.Column(db.String(50))
    loyalty_points = db.Column(db.Float, default=0.0)
    total_spent = db.Column(db.Float, default=0.0)
    visit_count = db.Column(db.Integer, default=0)
    customer_type = db.Column(db.String(20), default='regular')  # regular, premium, vip
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bills = db.relationship('Bill', backref='customer', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'gst_number': self.gst_number,
            'loyalty_points': self.loyalty_points,
            'total_spent': self.total_spent,
            'visit_count': self.visit_count,
            'customer_type': self.customer_type
        }

class Bill(db.Model):
    __tablename__ = 'bills'
    id = db.Column(db.Integer, primary_key=True)
    bill_number = db.Column(db.String(50), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'))
    subtotal = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    discount_percent = db.Column(db.Float, default=0.0)
    cgst_amount = db.Column(db.Float, default=0.0)
    sgst_amount = db.Column(db.Float, default=0.0)
    igst_amount = db.Column(db.Float, default=0.0)
    total_tax = db.Column(db.Float, default=0.0)
    loyalty_points_used = db.Column(db.Float, default=0.0)
    loyalty_points_earned = db.Column(db.Float, default=0.0)
    grand_total = db.Column(db.Float, nullable=False)
    payment_status = db.Column(db.String(20), default='paid')  # paid, pending, partial
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('BillItem', backref='bill', lazy=True, cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='bill', lazy=True, cascade='all, delete-orphan')
    user = db.relationship('User', backref='bills')
    
    def to_dict(self):
        return {
            'id': self.id,
            'bill_number': self.bill_number,
            'customer_id': self.customer_id,
            'customer_name': self.customer.name if self.customer else 'Walk-in',
            'subtotal': self.subtotal,
            'discount_amount': self.discount_amount,
            'cgst_amount': self.cgst_amount,
            'sgst_amount': self.sgst_amount,
            'total_tax': self.total_tax,
            'grand_total': self.grand_total,
            'payment_status': self.payment_status,
            'created_at': self.created_at.isoformat(),
            'items': [item.to_dict() for item in self.items],
            'payments': [p.to_dict() for p in self.payments]
        }

class BillItem(db.Model):
    __tablename__ = 'bill_items'
    id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200))
    quantity = db.Column(db.Float, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    discount_percent = db.Column(db.Float, default=0.0)
    tax_rate = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    total_price = db.Column(db.Float, nullable=False)
    product = db.relationship('Product', backref='bill_items')
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'discount_percent': self.discount_percent,
            'tax_rate': self.tax_rate,
            'tax_amount': self.tax_amount,
            'total_price': self.total_price
        }

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'), nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)  # cash, upi, card, split
    amount = db.Column(db.Float, nullable=False)
    reference_number = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'payment_method': self.payment_method,
            'amount': self.amount,
            'reference_number': self.reference_number
        }

class PurchaseOrder(db.Model):
    __tablename__ = 'purchase_orders'
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(50), unique=True, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, received, cancelled
    total_amount = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    expected_date = db.Column(db.Date)
    received_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('PurchaseOrderItem', backref='purchase_order', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'po_number': self.po_number,
            'supplier_id': self.supplier_id,
            'supplier_name': self.supplier.name if self.supplier else None,
            'status': self.status,
            'total_amount': self.total_amount,
            'created_at': self.created_at.isoformat(),
            'items': [item.to_dict() for item in self.items]
        }

class PurchaseOrderItem(db.Model):
    __tablename__ = 'purchase_order_items'
    id = db.Column(db.Integer, primary_key=True)
    po_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    product = db.relationship('Product', backref='po_items')
    
    def to_dict(self):
        return {
            'product_id': self.product_id,
            'product_name': self.product.name if self.product else None,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price
        }

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50))  # low_stock, expiry, daily_report
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'message': self.message,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat()
        }

def seed_data():
    """Seed initial data if database is empty"""
    if User.query.count() > 0:
        return
    
    # Create default store
    store = Store(
        name="NexusPOS Main Store",
        address="123 Business Park, Commerce Street",
        phone="+91-9876543210",
        email="info@nexuspos.com",
        gst_number="29ABCDE1234F1Z5"
    )
    db.session.add(store)
    db.session.flush()
    
    # Create admin user
    admin = User(
        username='admin',
        email='admin@nexuspos.com',
        full_name='System Administrator',
        role='admin',
        store_id=store.id
    )
    admin.set_password('admin123')
    
    manager = User(
        username='manager',
        email='manager@nexuspos.com',
        full_name='Store Manager',
        role='manager',
        store_id=store.id
    )
    manager.set_password('manager123')
    
    staff = User(
        username='staff',
        email='staff@nexuspos.com',
        full_name='Sales Staff',
        role='staff',
        store_id=store.id
    )
    staff.set_password('staff123')
    
    db.session.add_all([admin, manager, staff])
    
    # Create categories
    cats = [
        Category(name='Electronics', description='Electronic items and gadgets'),
        Category(name='Groceries', description='Daily grocery items'),
        Category(name='Clothing', description='Apparel and accessories'),
        Category(name='Beverages', description='Drinks and beverages'),
        Category(name='Stationery', description='Office and school supplies'),
    ]
    db.session.add_all(cats)
    db.session.flush()
    
    # Create suppliers
    sup1 = Supplier(name='TechSupply Co.', contact_person='Rajesh Kumar', email='rajesh@techsupply.com', phone='9876543210')
    sup2 = Supplier(name='Fresh Mart Wholesale', contact_person='Priya Sharma', email='priya@freshmart.com', phone='9876543211')
    db.session.add_all([sup1, sup2])
    db.session.flush()
    
    # Create products
    products = [
        Product(name='USB-C Charging Cable 2m', sku='ELEC001', barcode='8901234567890', category_id=cats[0].id, supplier_id=sup1.id, purchase_price=120, selling_price=299, mrp=350, tax_rate=18, stock_quantity=50, min_stock_level=10, unit='piece'),
        Product(name='Wireless Mouse', sku='ELEC002', barcode='8901234567891', category_id=cats[0].id, supplier_id=sup1.id, purchase_price=450, selling_price=899, mrp=1200, tax_rate=18, stock_quantity=30, min_stock_level=5, unit='piece'),
        Product(name='Basmati Rice 5kg', sku='GROC001', barcode='8901234567892', category_id=cats[1].id, supplier_id=sup2.id, purchase_price=280, selling_price=380, mrp=420, tax_rate=5, stock_quantity=100, min_stock_level=20, unit='pack'),
        Product(name='Refined Oil 1L', sku='GROC002', barcode='8901234567893', category_id=cats[1].id, supplier_id=sup2.id, purchase_price=95, selling_price=130, mrp=150, tax_rate=5, stock_quantity=8, min_stock_level=15, unit='bottle'),
        Product(name='Cotton T-Shirt (M)', sku='CLTH001', barcode='8901234567894', category_id=cats[2].id, supplier_id=sup1.id, purchase_price=200, selling_price=499, mrp=799, tax_rate=12, stock_quantity=45, min_stock_level=10, unit='piece'),
        Product(name='Mineral Water 1L', sku='BEV001', barcode='8901234567895', category_id=cats[3].id, supplier_id=sup2.id, purchase_price=12, selling_price=20, mrp=25, tax_rate=12, stock_quantity=200, min_stock_level=50, unit='bottle'),
        Product(name='Cola 500ml', sku='BEV002', barcode='8901234567896', category_id=cats[3].id, supplier_id=sup2.id, purchase_price=18, selling_price=35, mrp=40, tax_rate=28, stock_quantity=150, min_stock_level=30, unit='bottle'),
        Product(name='A4 Paper Ream 500 sheets', sku='STAT001', barcode='8901234567897', category_id=cats[4].id, supplier_id=sup1.id, purchase_price=180, selling_price=250, mrp=300, tax_rate=18, stock_quantity=6, min_stock_level=10, unit='ream'),
        Product(name='Ball Pen (Blue) Pack of 10', sku='STAT002', barcode='8901234567898', category_id=cats[4].id, supplier_id=sup1.id, purchase_price=40, selling_price=80, mrp=100, tax_rate=18, stock_quantity=75, min_stock_level=20, unit='pack'),
        Product(name='Bluetooth Speaker', sku='ELEC003', barcode='8901234567899', category_id=cats[0].id, supplier_id=sup1.id, purchase_price=800, selling_price=1499, mrp=2000, tax_rate=18, stock_quantity=20, min_stock_level=5, unit='piece'),
    ]
    db.session.add_all(products)
    
    # Create sample customers
    customers = [
        Customer(name='Arjun Mehta', email='arjun@example.com', phone='9000000001', address='12 Main St, Mumbai', loyalty_points=150, total_spent=5000, visit_count=8, customer_type='premium'),
        Customer(name='Sneha Patel', email='sneha@example.com', phone='9000000002', address='45 Park Ave, Delhi', loyalty_points=320, total_spent=12000, visit_count=15, customer_type='vip'),
        Customer(name='Ravi Sharma', email='ravi@example.com', phone='9000000003', loyalty_points=50, total_spent=1500, visit_count=3, customer_type='regular'),
    ]
    db.session.add_all(customers)
    
    db.session.commit()
    print("✅ Database seeded successfully!")
