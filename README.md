# ⚡ NexusPOS — Enterprise Smart Billing & POS System

A full-stack, industry-grade **Point of Sale system** built with Python Flask, SQLite, and vanilla JS.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the application
```bash
python run.py
```

### 3. Open in browser
```
http://localhost:5000
```

### 4. Login with demo credentials
| Role    | Username | Password    |
|---------|----------|-------------|
| Admin   | admin    | admin123    |
| Manager | manager  | manager123  |
| Staff   | staff    | staff123    |

---

## 🗂 Project Structure

```
billing-system/
├── app/
│   ├── __init__.py          # App factory
│   ├── models.py            # All DB models + seed data
│   ├── routes/
│   │   ├── auth.py          # Login/logout/user management
│   │   ├── billing.py       # POS billing & invoices
│   │   ├── inventory.py     # Product & stock management
│   │   ├── analytics.py     # Charts & AI insights
│   │   ├── customer.py      # CRM & loyalty points
│   │   ├── supplier.py      # Supplier & purchase orders
│   │   └── dashboard.py     # Main dashboard
│   ├── services/
│   │   ├── billing_service.py   # Bill creation & PDF generation
│   │   └── ai_service.py        # AI-powered business insights
│   ├── static/
│   │   ├── css/main.css     # Dark enterprise theme
│   │   └── js/app.js        # Core JS utilities
│   └── templates/
│       ├── base.html        # Sidebar layout
│       ├── login.html       # Login page
│       ├── dashboard.html   # Main dashboard
│       ├── billing.html     # POS interface
│       ├── inventory.html   # Inventory management
│       ├── analytics.html   # Analytics & charts
│       ├── customers.html   # Customer CRM
│       └── suppliers.html   # Supplier & PO management
├── config.py                # Configuration & constants
├── run.py                   # Entry point
└── requirements.txt
```

---

## ✅ Features Implemented

### Core POS
- ✅ Product search (by name, SKU, barcode)
- ✅ Cart management with quantity & per-item discounts
- ✅ GST calculation (CGST + SGST split)
- ✅ Bill-level discount
- ✅ Multi-payment (Cash, UPI, Card, Split)
- ✅ PDF invoice generation with company logo, QR info
- ✅ Walk-in & registered customer billing

### Inventory
- ✅ Add/edit/deactivate products
- ✅ Categories & SKU/Barcode support
- ✅ Auto stock deduction after each sale
- ✅ Low stock alerts & notifications
- ✅ Expiry date tracking
- ✅ Manual stock adjustments
- ✅ Profit margin calculation

### Customer CRM
- ✅ Customer registration & profile
- ✅ Purchase history
- ✅ Loyalty points (earn on purchase, redeem for discount)
- ✅ Auto customer type upgrade (Regular → Premium → VIP)

### Supplier Management
- ✅ Supplier profiles
- ✅ Create Purchase Orders
- ✅ Receive PO → auto-updates stock
- ✅ Payment terms tracking

### Analytics Dashboard
- ✅ Real-time revenue stats (today / month)
- ✅ Daily & monthly revenue charts (Chart.js)
- ✅ Top-selling products (horizontal bar)
- ✅ Payment method breakdown (pie/doughnut)
- ✅ Category-wise sales
- ✅ Profit analysis table with margin bars

### AI Insights
- ✅ Trending product detection (week-over-week growth)
- ✅ Smart restock suggestions (based on sales velocity)
- ✅ Revenue trend insight (weekly comparison)
- ✅ Customer behaviour summary
- ✅ Slow-moving inventory detection

### Authentication
- ✅ Role-based access (Admin, Manager, Staff)
- ✅ Secure password hashing (Werkzeug)
- ✅ Session management (Flask-Login)
- ✅ User management (Admin only)

---

## ⚙️ Configuration (config.py)

| Setting              | Default           | Description                |
|----------------------|-------------------|----------------------------|
| COMPANY_NAME         | NexusPOS Enterprise | Shown on invoices        |
| CGST_RATE            | 9%                | CGST tax rate              |
| SGST_RATE            | 9%                | SGST tax rate              |
| POINTS_PER_RUPEE     | 0.1               | Loyalty points earned      |
| POINTS_REDEMPTION    | 0.5               | ₹ value per loyalty point  |
| LOW_STOCK_THRESHOLD  | 10                | Default low stock level    |

---

## 🗄️ Database Tables

| Table               | Purpose                          |
|---------------------|----------------------------------|
| users               | Staff accounts with roles        |
| stores              | Multi-store support              |
| categories          | Product categories               |
| products            | Product catalog                  |
| customers           | Customer CRM                     |
| bills               | Sales transactions               |
| bill_items          | Line items per bill              |
| payments            | Payment records (multi-method)   |
| suppliers           | Supplier profiles                |
| purchase_orders     | Stock procurement orders         |
| purchase_order_items| PO line items                    |
| notifications       | System alerts                    |

---

## 🔌 REST API Endpoints

### Auth
- `POST /auth/login` — Login
- `GET  /auth/logout` — Logout
- `GET  /auth/api/users` — List users (admin)
- `POST /auth/api/users` — Create user (admin)

### Billing
- `POST /billing/api/create` — Create bill
- `GET  /billing/api/bills` — List bills
- `GET  /billing/api/bills/<id>/pdf` — Download invoice PDF
- `GET  /billing/api/search-product` — Product search
- `GET  /billing/api/today-stats` — Today's stats

### Inventory
- `GET  /inventory/api/products` — List products
- `POST /inventory/api/products` — Add product
- `PUT  /inventory/api/products/<id>` — Update product
- `POST /inventory/api/products/<id>/stock` — Adjust stock
- `GET  /inventory/api/low-stock` — Low stock alert
- `GET  /inventory/api/expiry-alert` — Expiry alerts

### Analytics
- `GET  /analytics/api/summary` — KPI summary
- `GET  /analytics/api/revenue` — Revenue over time
- `GET  /analytics/api/top-products` — Top sellers
- `GET  /analytics/api/payment-breakdown` — Payment methods
- `GET  /analytics/api/category-sales` — Category breakdown
- `GET  /analytics/api/profit-analysis` — Profit per product
- `GET  /analytics/api/ai-insights` — AI recommendations

### Customers
- `GET  /customers/api/customers` — List/search customers
- `POST /customers/api/customers` — Add customer
- `PUT  /customers/api/customers/<id>` — Update customer
- `GET  /customers/api/customers/<id>/history` — Purchase history

### Suppliers
- `GET  /suppliers/api/suppliers` — List suppliers
- `POST /suppliers/api/suppliers` — Add supplier
- `GET  /suppliers/api/purchase-orders` — List POs
- `POST /suppliers/api/purchase-orders` — Create PO
- `POST /suppliers/api/purchase-orders/<id>/receive` — Receive PO

---

## 📦 Tech Stack

| Layer    | Technology                     |
|----------|--------------------------------|
| Backend  | Python 3.x, Flask 3.0          |
| ORM      | SQLAlchemy 2.0                 |
| Database | SQLite (default) / MySQL       |
| Auth     | Flask-Login + Werkzeug         |
| PDF      | fpdf2                          |
| Charts   | Chart.js 4.x                   |
| Frontend | HTML5, CSS3, Vanilla JS        |
| Fonts    | Sora + JetBrains Mono (Google) |

---

## 🔧 Switching to MySQL

In `config.py`, change:
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://user:password@localhost/nexuspos'
```
Then install: `pip install pymysql`
