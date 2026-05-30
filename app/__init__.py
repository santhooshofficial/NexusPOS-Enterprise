from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import Config
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Ensure upload/invoice folders exist
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'app/static/uploads'), exist_ok=True)
    os.makedirs(app.config.get('INVOICE_FOLDER', 'app/static/invoices'), exist_ok=True)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    CORS(app)
    
    from app.routes.auth import auth_bp
    from app.routes.billing import billing_bp
    from app.routes.inventory import inventory_bp
    from app.routes.analytics import analytics_bp
    from app.routes.customer import customer_bp
    from app.routes.supplier import supplier_bp
    from app.routes.dashboard import dashboard_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(billing_bp, url_prefix='/billing')
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(customer_bp, url_prefix='/customers')
    app.register_blueprint(supplier_bp, url_prefix='/suppliers')
    app.register_blueprint(dashboard_bp)
    
    with app.app_context():
        from app import models
        db.create_all()
        models.seed_data()
    
    return app
