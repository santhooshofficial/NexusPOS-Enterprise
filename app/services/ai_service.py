from app.models import db, Bill, BillItem, Product, Customer
from datetime import datetime, timedelta, date
from sqlalchemy import func
from collections import defaultdict

class AIService:
    
    @staticmethod
    def generate_insights():
        insights = []
        
        # 1. Best-selling product prediction
        top_products = AIService._get_top_selling_trend()
        if top_products:
            insights.append({
                'type': 'trending',
                'icon': '🔥',
                'title': 'Trending Products',
                'message': f"'{top_products[0]['name']}' is your fastest-growing product with {top_products[0]['growth']:.0f}% growth this week.",
                'action': 'View Product',
                'severity': 'success'
            })
        
        # 2. Restock suggestions
        restock = AIService._get_restock_suggestions()
        if restock:
            items = ', '.join([r['name'] for r in restock[:3]])
            insights.append({
                'type': 'restock',
                'icon': '📦',
                'title': 'Restock Suggestion',
                'message': f"Based on sales velocity, restock these items soon: {items}",
                'action': 'Create PO',
                'severity': 'warning'
            })
        
        # 3. Revenue insight
        revenue_insight = AIService._revenue_insight()
        if revenue_insight:
            insights.append(revenue_insight)
        
        # 4. Customer behavior
        customer_insight = AIService._customer_insight()
        if customer_insight:
            insights.append(customer_insight)
        
        # 5. Slow-moving products
        slow_movers = AIService._slow_movers()
        if slow_movers:
            insights.append({
                'type': 'slow_mover',
                'icon': '⚠️',
                'title': 'Slow-Moving Inventory',
                'message': f"Consider a discount on '{slow_movers[0]}' — no sales in the last 14 days.",
                'action': 'Apply Discount',
                'severity': 'info'
            })
        
        return insights
    
    @staticmethod
    def _get_top_selling_trend():
        """Compare last 7 days vs previous 7 days"""
        today = date.today()
        last_week_start = today - timedelta(days=7)
        prev_week_start = today - timedelta(days=14)
        
        def get_sales(start, end):
            return db.session.query(
                BillItem.product_id,
                BillItem.product_name,
                func.sum(BillItem.quantity).label('qty')
            ).join(Bill).filter(
                func.date(Bill.created_at) >= start,
                func.date(Bill.created_at) < end,
                Bill.payment_status != 'cancelled'
            ).group_by(BillItem.product_id, BillItem.product_name).all()
        
        current = {r.product_id: r.qty for r in get_sales(last_week_start, today)}
        previous = {r.product_id: r.qty for r in get_sales(prev_week_start, last_week_start)}
        
        trends = []
        for pid, qty in current.items():
            prev_qty = previous.get(pid, 0)
            if prev_qty > 0:
                growth = ((float(qty) - float(prev_qty)) / float(prev_qty)) * 100
                if growth > 0:
                    product = Product.query.get(pid)
                    trends.append({'id': pid, 'name': product.name if product else 'Unknown', 'growth': growth})
        
        trends.sort(key=lambda x: x['growth'], reverse=True)
        return trends[:3]
    
    @staticmethod
    def _get_restock_suggestions():
        """Products with high sales velocity and low stock"""
        since = date.today() - timedelta(days=7)
        results = db.session.query(
            BillItem.product_id,
            BillItem.product_name,
            func.sum(BillItem.quantity).label('weekly_sales')
        ).join(Bill).filter(
            func.date(Bill.created_at) >= since,
            Bill.payment_status != 'cancelled'
        ).group_by(BillItem.product_id, BillItem.product_name).all()
        
        suggestions = []
        for r in results:
            product = Product.query.get(r.product_id)
            if product and product.stock_quantity > 0:
                daily_rate = float(r.weekly_sales) / 7
                days_remaining = product.stock_quantity / daily_rate if daily_rate > 0 else 999
                if days_remaining < 14:
                    suggestions.append({
                        'id': r.product_id,
                        'name': r.product_name,
                        'days_remaining': round(days_remaining, 1),
                        'daily_rate': round(daily_rate, 2)
                    })
        
        suggestions.sort(key=lambda x: x['days_remaining'])
        return suggestions[:5]
    
    @staticmethod
    def _revenue_insight():
        today = date.today()
        this_week = db.session.query(func.sum(Bill.grand_total)).filter(
            func.date(Bill.created_at) >= today - timedelta(days=7),
            Bill.payment_status != 'cancelled'
        ).scalar() or 0
        
        last_week = db.session.query(func.sum(Bill.grand_total)).filter(
            func.date(Bill.created_at) >= today - timedelta(days=14),
            func.date(Bill.created_at) < today - timedelta(days=7),
            Bill.payment_status != 'cancelled'
        ).scalar() or 0
        
        if last_week > 0:
            change = ((float(this_week) - float(last_week)) / float(last_week)) * 100
            direction = "up" if change > 0 else "down"
            emoji = "📈" if change > 0 else "📉"
            severity = "success" if change > 0 else "danger"
            return {
                'type': 'revenue',
                'icon': emoji,
                'title': 'Weekly Revenue Trend',
                'message': f"Revenue is {direction} {abs(change):.1f}% compared to last week. This week: ₹{this_week:,.0f} vs ₹{last_week:,.0f}.",
                'action': 'View Analytics',
                'severity': severity
            }
        return None
    
    @staticmethod
    def _customer_insight():
        total = Customer.query.count()
        vip = Customer.query.filter_by(customer_type='vip').count()
        new_this_month = Customer.query.filter(
            func.date(Customer.created_at) >= date.today().replace(day=1)
        ).count()
        
        if total > 0:
            return {
                'type': 'customer',
                'icon': '👥',
                'title': 'Customer Intelligence',
                'message': f"{new_this_month} new customers this month. {vip} VIP customers drive {round(vip/total*100, 0):.0f}% of loyalty transactions.",
                'action': 'View Customers',
                'severity': 'info'
            }
        return None
    
    @staticmethod
    def _slow_movers():
        since = date.today() - timedelta(days=14)
        sold_ids = db.session.query(BillItem.product_id).join(Bill).filter(
            func.date(Bill.created_at) >= since
        ).distinct().all()
        sold_ids = [r[0] for r in sold_ids]
        
        slow = Product.query.filter(
            Product.is_active == True,
            Product.stock_quantity > 0,
            ~Product.id.in_(sold_ids) if sold_ids else True
        ).limit(3).all()
        
        return [p.name for p in slow]
