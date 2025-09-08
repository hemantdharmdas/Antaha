# app.py - Complete code with product-category linking and featured pieces
from flask import Flask
from flask_login import LoginManager
import os
import json


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'luxury-boutique-secret-key-2025')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///luxury_boutique.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Import db from models and initialize with app
    from models import db
    db.init_app(app)

    # Initialize login manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Register custom Jinja2 filter for JSON parsing
    def fromjson_filter(value):
        try:
            if isinstance(value, str):
                return json.loads(value)
            return value
        except (json.JSONDecodeError, TypeError):
            return []
    
    app.jinja_env.filters['fromjson'] = fromjson_filter

    # Import models after db initialization
    from models import User, Category, Product, CartItem, Order, OrderItem, Wishlist

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_cart_count():
        from flask_login import current_user
        from flask import session
        if current_user.is_authenticated:
            cart_count = CartItem.query.filter_by(user_id=current_user.id).count()
        else:
            cart_items = session.get('cart_items', [])
            cart_count = len(cart_items)
        return dict(cart_count=cart_count)

    # Register blueprints
    from routes import main, auth, admin
    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(admin, url_prefix='/admin')

    return app


def initialize_data():
    """Create categories and link existing products to them"""
    from models import Category, Product, db
    
    try:
        # Create categories if they don't exist
        if Category.query.count() == 0:
            categories = [
                Category(
                    name='Jewellery', 
                    slug='jewellery', 
                    description='Exquisite luxury jewelry collection crafted with precision'
                ),
                Category(
                    name='Clothing', 
                    slug='clothing', 
                    description='Premium fashion apparel for the discerning individual'
                ),
                Category(
                    name='Home Accessories', 
                    slug='home-accessories', 
                    description='Elegant home decor and accessories for sophisticated living'
                )
            ]
            
            for category in categories:
                db.session.add(category)
            db.session.commit()
            print("✅ Categories created successfully!")
        
        # Get categories
        jewellery_cat = Category.query.filter_by(slug='jewellery').first()
        clothing_cat = Category.query.filter_by(slug='clothing').first()
        home_cat = Category.query.filter_by(slug='home-accessories').first()
        
        # Link products without category_id to categories
        products_without_category = Product.query.filter_by(category_id=None).all()
        
        if products_without_category:
            for i, product in enumerate(products_without_category):
                # Assign products to categories in rotation
                if i % 3 == 0 and jewellery_cat:
                    product.category_id = jewellery_cat.id
                elif i % 3 == 1 and clothing_cat:
                    product.category_id = clothing_cat.id
                elif home_cat:
                    product.category_id = home_cat.id
            
            db.session.commit()
            print(f"✅ Linked {len(products_without_category)} products to categories!")
        
        # Mark some products as featured for homepage
        all_products = Product.query.all()
        featured_count = 0
        
        for product in all_products:
            if not product.is_featured and featured_count < 4:
                product.is_featured = True
                featured_count += 1
        
        if featured_count > 0:
            db.session.commit()
            print(f"✅ Marked {featured_count} products as featured!")
        
        # Print current status
        for cat in [jewellery_cat, clothing_cat, home_cat]:
            if cat:
                count = Product.query.filter_by(category_id=cat.id).count()
                print(f"✅ {cat.name}: {count} products")
        
        featured_products_count = Product.query.filter_by(is_featured=True).count()
        print(f"✅ Featured products: {featured_products_count}")
                
    except Exception as e:
        print(f"❌ Error initializing data: {e}")
        db.session.rollback()


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        from models import db
        db.create_all()
        initialize_data()
    app.run(debug=True)

# For Gunicorn deployment
app = create_app()
with app.app_context():
    from models import db
    db.create_all()
    initialize_data()
