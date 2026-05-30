from flask import Blueprint, render_template, request, jsonify, send_file, current_app
from flask_login import login_required, current_user
from app.models import db, Bill, BillItem, Product, Customer, Payment, Notification
from app.services.billing_service import BillingService
from datetime import datetime
import os

billing_bp = Blueprint('billing', __name__)

@billing_bp.route('/')
@login_required
def index():
    return render_template('billing.html')

@billing_bp.route('/api/create', methods=['POST'])
@login_required
def create_bill():
    data = request.get_json()
    try:
        bill = BillingService.create_bill(data, current_user.id)
        return jsonify({'success': True, 'bill': bill.to_dict(), 'bill_id': bill.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@billing_bp.route('/api/bills', methods=['GET'])
@login_required
def get_bills():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    customer_id = request.args.get('customer_id', type=int)
    
    query = Bill.query
    if date_from:
        query = query.filter(Bill.created_at >= date_from)
    if date_to:
        query = query.filter(Bill.created_at <= date_to)
    if customer_id:
        query = query.filter_by(customer_id=customer_id)
    
    bills = query.order_by(Bill.created_at.desc()).paginate(page=page, per_page=per_page)
    return jsonify({
        'bills': [b.to_dict() for b in bills.items],
        'total': bills.total,
        'pages': bills.pages,
        'current_page': page
    })

@billing_bp.route('/api/bills/<int:bill_id>', methods=['GET'])
@login_required
def get_bill(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    return jsonify(bill.to_dict())

@billing_bp.route('/api/bills/<int:bill_id>/pdf', methods=['GET'])
@login_required
def download_invoice(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    pdf_path = BillingService.generate_pdf(bill, current_app.config)
    return send_file(pdf_path, as_attachment=True, download_name=f"Invoice_{bill.bill_number}.pdf")

@billing_bp.route('/api/search-product', methods=['GET'])
@login_required
def search_product():
    query = request.args.get('q', '')
    barcode = request.args.get('barcode', '')
    
    if barcode:
        products = Product.query.filter_by(barcode=barcode, is_active=True).all()
    else:
        products = Product.query.filter(
            Product.is_active == True,
            (Product.name.ilike(f'%{query}%') | Product.sku.ilike(f'%{query}%'))
        ).limit(10).all()
    
    return jsonify([p.to_dict() for p in products])

@billing_bp.route('/api/bills/<int:bill_id>/cancel', methods=['POST'])
@login_required
def cancel_bill(bill_id):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({'error': 'Unauthorized'}), 403
    bill = Bill.query.get_or_404(bill_id)
    if bill.payment_status == 'cancelled':
        return jsonify({'error': 'Bill already cancelled'}), 400
    
    # Restore stock
    for item in bill.items:
        product = Product.query.get(item.product_id)
        if product:
            product.stock_quantity += item.quantity
    
    bill.payment_status = 'cancelled'
    db.session.commit()
    return jsonify({'success': True})

@billing_bp.route('/api/today-stats', methods=['GET'])
@login_required
def today_stats():
    today = datetime.utcnow().date()
    bills = Bill.query.filter(
        db.func.date(Bill.created_at) == today,
        Bill.payment_status != 'cancelled'
    ).all()
    
    total_revenue = sum(b.grand_total for b in bills)
    total_tax = sum(b.total_tax for b in bills)
    return jsonify({
        'total_bills': len(bills),
        'total_revenue': round(total_revenue, 2),
        'total_tax': round(total_tax, 2),
        'avg_bill_value': round(total_revenue / len(bills), 2) if bills else 0
    })
