import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'nexus-pos-secret-key-2024-enterprise'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'nexuspos.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-nexus-pos-secret'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    
    # Company Info
    COMPANY_NAME = "NexusPOS Enterprise"
    COMPANY_ADDRESS = "123 Business Park, Commerce Street"
    COMPANY_PHONE = "+91-9876543210"
    COMPANY_EMAIL = "info@nexuspos.com"
    COMPANY_GST = "29ABCDE1234F1Z5"
    
    # Tax Rates
    CGST_RATE = 9.0
    SGST_RATE = 9.0
    IGST_RATE = 18.0
    
    # Loyalty Points
    POINTS_PER_RUPEE = 0.1
    POINTS_REDEMPTION_VALUE = 0.5  # 1 point = 0.5 rupees
    
    # Low Stock Threshold
    LOW_STOCK_THRESHOLD = 10
    
    # Mail Settings
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
    INVOICE_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'invoices')
