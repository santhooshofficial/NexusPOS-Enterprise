from app.models import db, Bill, BillItem, Product, Customer, Payment, Notification
from datetime import datetime
from config import Config
import os

class BillingService:
    
    @staticmethod
    def generate_bill_number():
        today = datetime.utcnow().strftime('%Y%m%d')
        count = Bill.query.filter(
            db.func.date(Bill.created_at) == datetime.utcnow().date()
        ).count() + 1
        return f"INV{today}{count:04d}"
    
    @staticmethod
    def create_bill(data, user_id):
        customer_id = data.get('customer_id')
        items_data = data.get('items', [])
        payment_methods = data.get('payments', [])
        discount_percent = float(data.get('discount_percent', 0))
        loyalty_points_used = float(data.get('loyalty_points_used', 0))
        notes = data.get('notes', '')
        
        # Validate items
        if not items_data:
            raise ValueError("No items in bill")
        
        # Create bill
        bill = Bill(
            bill_number=BillingService.generate_bill_number(),
            customer_id=customer_id if customer_id else None,
            user_id=user_id,
            discount_percent=discount_percent,
            loyalty_points_used=loyalty_points_used,
            notes=notes,
            grand_total=0
        )
        db.session.add(bill)
        db.session.flush()
        
        subtotal = 0
        total_cgst = 0
        total_sgst = 0
        
        for item_data in items_data:
            product = Product.query.get(item_data['product_id'])
            if not product:
                raise ValueError(f"Product {item_data['product_id']} not found")
            
            qty = float(item_data['quantity'])
            if product.stock_quantity < qty:
                raise ValueError(f"Insufficient stock for {product.name}")
            
            unit_price = float(item_data.get('unit_price', product.selling_price))
            item_discount = float(item_data.get('discount_percent', 0))
            discounted_price = unit_price * (1 - item_discount / 100)
            
            # Calculate tax (GST split)
            tax_rate = product.tax_rate
            item_base = discounted_price * qty
            cgst = item_base * (tax_rate / 2) / 100
            sgst = item_base * (tax_rate / 2) / 100
            tax_amount = cgst + sgst
            total_price = item_base + tax_amount
            
            bill_item = BillItem(
                bill_id=bill.id,
                product_id=product.id,
                product_name=product.name,
                quantity=qty,
                unit_price=unit_price,
                discount_percent=item_discount,
                tax_rate=tax_rate,
                tax_amount=round(tax_amount, 2),
                total_price=round(total_price, 2)
            )
            db.session.add(bill_item)
            
            subtotal += item_base
            total_cgst += cgst
            total_sgst += sgst
            
            # Deduct stock
            product.stock_quantity -= qty
            
            # Check low stock
            if product.is_low_stock:
                notif = Notification(
                    type='low_stock',
                    message=f"Low stock alert: {product.name} has only {product.stock_quantity} {product.unit}(s) left"
                )
                db.session.add(notif)
        
        # Apply bill-level discount
        discount_amount = subtotal * discount_percent / 100
        total_tax = total_cgst + total_sgst
        
        # Calculate loyalty discount
        loyalty_discount = loyalty_points_used * Config.POINTS_REDEMPTION_VALUE
        
        grand_total = subtotal - discount_amount + total_tax - loyalty_discount
        
        bill.subtotal = round(subtotal, 2)
        bill.discount_amount = round(discount_amount, 2)
        bill.cgst_amount = round(total_cgst, 2)
        bill.sgst_amount = round(total_sgst, 2)
        bill.total_tax = round(total_tax, 2)
        bill.grand_total = round(grand_total, 2)
        bill.payment_status = 'paid'
        
        # Add loyalty points earned
        loyalty_earned = grand_total * Config.POINTS_PER_RUPEE
        bill.loyalty_points_earned = round(loyalty_earned, 2)
        
        # Update customer
        if customer_id:
            customer = Customer.query.get(customer_id)
            if customer:
                customer.total_spent += grand_total
                customer.visit_count += 1
                customer.loyalty_points = customer.loyalty_points - loyalty_points_used + loyalty_earned
                if customer.loyalty_points < 0:
                    customer.loyalty_points = 0
                # Upgrade customer type
                if customer.total_spent >= 50000:
                    customer.customer_type = 'vip'
                elif customer.total_spent >= 10000:
                    customer.customer_type = 'premium'
        
        # Record payments
        for payment_data in payment_methods:
            payment = Payment(
                bill_id=bill.id,
                payment_method=payment_data['method'],
                amount=float(payment_data['amount']),
                reference_number=payment_data.get('reference', '')
            )
            db.session.add(payment)
        
        db.session.commit()
        return bill
    
    @staticmethod
    def generate_pdf(bill, config):
        try:
            from fpdf import FPDF
        except ImportError:
            raise ImportError("fpdf2 not installed. Run: pip install fpdf2")
        
        invoice_dir = config.get('INVOICE_FOLDER', 'app/static/invoices')
        os.makedirs(invoice_dir, exist_ok=True)
        pdf_path = os.path.join(invoice_dir, f"Invoice_{bill.bill_number}.pdf")
        
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Header
        pdf.set_fill_color(30, 30, 60)
        pdf.rect(0, 0, 210, 35, 'F')
        pdf.set_text_color(255, 255, 255)
        pdf.set_font('Helvetica', 'B', 20)
        pdf.set_xy(10, 8)
        pdf.cell(130, 10, config.get('COMPANY_NAME', 'NexusPOS'), ln=0)
        pdf.set_font('Helvetica', '', 9)
        pdf.set_xy(10, 20)
        pdf.cell(190, 5, config.get('COMPANY_ADDRESS', ''), ln=1)
        pdf.set_xy(10, 26)
        pdf.cell(100, 5, f"Phone: {config.get('COMPANY_PHONE', '')} | GST: {config.get('COMPANY_GST', '')}", ln=0)
        
        # Invoice title
        pdf.set_fill_color(245, 245, 250)
        pdf.rect(0, 35, 210, 20, 'F')
        pdf.set_text_color(30, 30, 60)
        pdf.set_font('Helvetica', 'B', 14)
        pdf.set_xy(10, 40)
        pdf.cell(100, 10, 'TAX INVOICE', ln=0)
        pdf.set_font('Helvetica', '', 10)
        pdf.set_xy(130, 38)
        pdf.cell(70, 5, f"Invoice No: {bill.bill_number}", ln=1)
        pdf.set_xy(130, 44)
        pdf.cell(70, 5, f"Date: {bill.created_at.strftime('%d-%m-%Y %H:%M')}", ln=1)
        
        # Customer info
        pdf.set_xy(10, 60)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.cell(40, 6, 'Bill To:', ln=0)
        pdf.set_font('Helvetica', '', 10)
        customer_name = bill.customer.name if bill.customer else 'Walk-in Customer'
        pdf.cell(140, 6, customer_name, ln=1)
        if bill.customer and bill.customer.phone:
            pdf.set_xy(10, 66)
            pdf.cell(40, 6, 'Phone:', ln=0)
            pdf.cell(140, 6, bill.customer.phone, ln=1)
        
        # Items table header
        pdf.set_xy(10, 80)
        pdf.set_fill_color(30, 30, 60)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.cell(8, 7, '#', border=0, fill=True)
        pdf.cell(75, 7, 'Item', border=0, fill=True)
        pdf.cell(18, 7, 'Qty', border=0, fill=True)
        pdf.cell(25, 7, 'Rate', border=0, fill=True)
        pdf.cell(15, 7, 'Tax%', border=0, fill=True)
        pdf.cell(25, 7, 'Tax Amt', border=0, fill=True)
        pdf.cell(25, 7, 'Total', border=0, fill=True, ln=1)
        
        # Items
        pdf.set_text_color(30, 30, 60)
        pdf.set_font('Helvetica', '', 9)
        fill = False
        for i, item in enumerate(bill.items, 1):
            pdf.set_fill_color(245, 245, 250) if fill else pdf.set_fill_color(255, 255, 255)
            pdf.cell(8, 6, str(i), border=0, fill=True)
            pdf.cell(75, 6, item.product_name[:38], border=0, fill=True)
            pdf.cell(18, 6, str(item.quantity), border=0, fill=True)
            pdf.cell(25, 6, f"Rs.{item.unit_price:.2f}", border=0, fill=True)
            pdf.cell(15, 6, f"{item.tax_rate}%", border=0, fill=True)
            pdf.cell(25, 6, f"Rs.{item.tax_amount:.2f}", border=0, fill=True)
            pdf.cell(25, 6, f"Rs.{item.total_price:.2f}", border=0, fill=True, ln=1)
            fill = not fill
        
        # Totals
        y = pdf.get_y() + 5
        pdf.set_xy(120, y)
        pdf.set_font('Helvetica', '', 9)
        
        def total_row(label, value, bold=False):
            nonlocal y
            pdf.set_xy(120, y)
            if bold:
                pdf.set_font('Helvetica', 'B', 10)
            else:
                pdf.set_font('Helvetica', '', 9)
            pdf.cell(50, 6, label, ln=0)
            pdf.cell(30, 6, f"Rs. {value:.2f}", ln=1, align='R')
            y += 6
        
        total_row('Subtotal:', bill.subtotal)
        if bill.discount_amount > 0:
            total_row(f'Discount ({bill.discount_percent}%):', -bill.discount_amount)
        total_row('CGST:', bill.cgst_amount)
        total_row('SGST:', bill.sgst_amount)
        if bill.loyalty_points_used > 0:
            total_row('Loyalty Discount:', -(bill.loyalty_points_used * 0.5))
        
        pdf.set_fill_color(30, 30, 60)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(120, y)
        pdf.set_font('Helvetica', 'B', 11)
        pdf.cell(80, 8, f"  GRAND TOTAL:  Rs. {bill.grand_total:.2f}", fill=True, ln=1)
        
        # Payment info
        y = pdf.get_y() + 5
        pdf.set_text_color(30, 30, 60)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_xy(10, y)
        pdf.cell(50, 6, 'Payment Method:', ln=0)
        pdf.set_font('Helvetica', '', 9)
        payments_str = ', '.join([f"{p.payment_method.upper()} Rs.{p.amount:.2f}" for p in bill.payments])
        pdf.cell(140, 6, payments_str, ln=1)
        
        if bill.loyalty_points_earned > 0:
            pdf.set_xy(10, pdf.get_y())
            pdf.set_font('Helvetica', 'I', 9)
            pdf.cell(190, 6, f"Loyalty Points Earned: {bill.loyalty_points_earned:.0f} points", ln=1)
        
        # Footer
        pdf.set_y(-20)
        pdf.set_font('Helvetica', 'I', 8)
        pdf.set_text_color(128, 128, 128)
        pdf.cell(190, 5, 'Thank you for your business! This is a computer-generated invoice.', align='C', ln=1)
        
        pdf.output(pdf_path)
        return pdf_path
