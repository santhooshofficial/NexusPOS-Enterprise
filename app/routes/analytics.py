from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from app.models import db, Bill, BillItem, Product, Customer, Payment
from datetime import datetime, timedelta, date
from sqlalchemy import func

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/')
@login_required
def index():
    return render_template('analytics.html')

@analytics_bp.route('/api/revenue', methods=['GET'])
@login_required
def revenue_data():
    period = request.args.get('period', 'monthly')
    
    if period == 'daily':
        days = 30
        data = []
        for i in range(days - 1, -1, -1):
            day = date.today() - timedelta(days=i)
            result = db.session.query(
                func.sum(Bill.grand_total).label('revenue'),
                func.count(Bill.id).label('transactions')
            ).filter(
                func.date(Bill.created_at) == day,
                Bill.payment_status != 'cancelled'
            ).first()
            data.append({
                'date': day.isoformat(),
                'revenue': round(float(result.revenue or 0), 2),
                'transactions': result.transactions or 0
            })
        return jsonify(data)
    
    elif period == 'monthly':
        data = []
        for i in range(11, -1, -1):
            d = date.today().replace(day=1) - timedelta(days=i * 30)
            month_start = d.replace(day=1)
            if d.month == 12:
                month_end = d.replace(day=31)
            else:
                month_end = (d.replace(month=d.month + 1, day=1) - timedelta(days=1))
            
            result = db.session.query(
                func.sum(Bill.grand_total).label('revenue'),
                func.count(Bill.id).label('transactions')
            ).filter(
                func.date(Bill.created_at) >= month_start,
                func.date(Bill.created_at) <= month_end,
                Bill.payment_status != 'cancelled'
            ).first()
            data.append({
                'month': month_start.strftime('%b %Y'),
                'revenue': round(float(result.revenue or 0), 2),
                'transactions': result.transactions or 0
            })
        return jsonify(data)
    
    return jsonify({'error': 'Invalid period'}), 400

@analytics_bp.route('/api/top-products', methods=['GET'])
@login_required
def top_products():
    limit = request.args.get('limit', 10, type=int)
    days = request.args.get('days', 30, type=int)
    since = date.today() - timedelta(days=days)
    
    results = db.session.query(
        BillItem.product_name,
        BillItem.product_id,
        func.sum(BillItem.quantity).label('total_qty'),
        func.sum(BillItem.total_price).label('total_revenue')
    ).join(Bill).filter(
        func.date(Bill.created_at) >= since,
        Bill.payment_status != 'cancelled'
    ).group_by(BillItem.product_id, BillItem.product_name
    ).order_by(func.sum(BillItem.total_price).desc()).limit(limit).all()
    
    return jsonify([{
        'product_name': r.product_name,
        'product_id': r.product_id,
        'total_qty': float(r.total_qty or 0),
        'total_revenue': round(float(r.total_revenue or 0), 2)
    } for r in results])

@analytics_bp.route('/api/payment-breakdown', methods=['GET'])
@login_required
def payment_breakdown():
    days = request.args.get('days', 30, type=int)
    since = date.today() - timedelta(days=days)
    
    results = db.session.query(
        Payment.payment_method,
        func.sum(Payment.amount).label('total'),
        func.count(Payment.id).label('count')
    ).join(Bill).filter(
        func.date(Bill.created_at) >= since,
        Bill.payment_status != 'cancelled'
    ).group_by(Payment.payment_method).all()
    
    return jsonify([{
        'method': r.payment_method,
        'total': round(float(r.total or 0), 2),
        'count': r.count
    } for r in results])

@analytics_bp.route('/api/category-sales', methods=['GET'])
@login_required
def category_sales():
    days = request.args.get('days', 30, type=int)
    since = date.today() - timedelta(days=days)
    
    from app.models import Category
    results = db.session.query(
        Category.name,
        func.sum(BillItem.total_price).label('revenue')
    ).join(Product, Product.category_id == Category.id
    ).join(BillItem, BillItem.product_id == Product.id
    ).join(Bill, Bill.id == BillItem.bill_id
    ).filter(
        func.date(Bill.created_at) >= since,
        Bill.payment_status != 'cancelled'
    ).group_by(Category.name).all()
    
    return jsonify([{'category': r.name, 'revenue': round(float(r.revenue or 0), 2)} for r in results])

@analytics_bp.route('/api/summary', methods=['GET'])
@login_required
def summary():
    today = date.today()
    month_start = today.replace(day=1)
    
    today_sales = db.session.query(func.sum(Bill.grand_total)).filter(
        func.date(Bill.created_at) == today,
        Bill.payment_status != 'cancelled'
    ).scalar() or 0
    
    month_sales = db.session.query(func.sum(Bill.grand_total)).filter(
        func.date(Bill.created_at) >= month_start,
        Bill.payment_status != 'cancelled'
    ).scalar() or 0
    
    total_customers = Customer.query.count()
    total_products = Product.query.filter_by(is_active=True).count()
    low_stock = Product.query.filter(
        Product.stock_quantity <= Product.min_stock_level,
        Product.is_active == True
    ).count()
    
    return jsonify({
        'today_sales': round(float(today_sales), 2),
        'month_sales': round(float(month_sales), 2),
        'total_customers': total_customers,
        'total_products': total_products,
        'low_stock_count': low_stock
    })

@analytics_bp.route('/api/ai-insights', methods=['GET'])
@login_required
def ai_insights():
    """AI-based insights using statistical analysis"""
    from app.services.ai_service import AIService
    insights = AIService.generate_insights()
    return jsonify(insights)

@analytics_bp.route('/api/profit-analysis', methods=['GET'])
@login_required
def profit_analysis():
    days = request.args.get('days', 30, type=int)
    since = date.today() - timedelta(days=days)
    
    results = db.session.query(
        BillItem.product_id,
        BillItem.product_name,
        func.sum(BillItem.quantity).label('qty'),
        func.sum(BillItem.total_price).label('revenue')
    ).join(Bill).filter(
        func.date(Bill.created_at) >= since,
        Bill.payment_status != 'cancelled'
    ).group_by(BillItem.product_id, BillItem.product_name).all()
    
    profit_data = []
    for r in results:
        product = Product.query.get(r.product_id)
        if product:
            cost = float(r.qty) * product.purchase_price
            revenue = float(r.revenue or 0)
            profit = revenue - cost
            profit_data.append({
                'product_name': r.product_name,
                'revenue': round(revenue, 2),
                'cost': round(cost, 2),
                'profit': round(profit, 2),
                'margin_percent': round((profit / revenue * 100) if revenue > 0 else 0, 2)
            })
    
    profit_data.sort(key=lambda x: x['profit'], reverse=True)
    return jsonify(profit_data[:20])
