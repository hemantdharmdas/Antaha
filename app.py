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
    """Create categories and sample products"""
    from models import Category, Product, ProductImage, db
    
    try:
        # Create categories
        if Category.query.count() == 0:
            categories = [
                Category(name='Jewellery', slug='jewellery', description='Exquisite luxury jewelry collection'),
                Category(name='Clothing', slug='clothing', description='Premium fashion apparel'),
                Category(name='Home Accessories', slug='home-accessories', description='Elegant home decor')
            ]
            
            for category in categories:
                db.session.add(category)
            db.session.commit()
            print("✅ Categories created!")
        
        # Create sample products if none exist
        if Product.query.count() == 0:
            jewellery_cat = Category.query.filter_by(slug='jewellery').first()
            clothing_cat = Category.query.filter_by(slug='clothing').first()
            home_cat = Category.query.filter_by(slug='home-accessories').first()
            
            sample_products = [
                # Jewellery
                Product(name='Luna Signet Ring', slug='luna-signet-ring', 
                       description='Elegant gold signet ring with celestial motifs', 
                       price=2800, material='18K Gold', category_id=jewellery_cat.id, is_featured=True),
                
                Product(name='Aria Chain Necklace', slug='aria-chain-necklace',
                       description='Delicate silver chain with pendant', 
                       price=1200, material='Sterling Silver', category_id=jewellery_cat.id, is_featured=True),
                
                Product(name='Celestial Ear Studs', slug='celestial-ear-studs',
                       description='Diamond studded earrings with star design', 
                       price=3500, material='Platinum', category_id=jewellery_cat.id),
                
                # Clothing  
                Product(name='Meridian Silk Blouse', slug='meridian-silk-blouse',
                       description='Premium silk blouse in ivory', 
                       price=1800, material='Pure Silk', category_id=clothing_cat.id, is_featured=True),
                
                Product(name='Compass Wool Coat', slug='compass-wool-coat',
                       description='Luxury wool coat for winter', 
                       price=4500, material='Merino Wool', category_id=clothing_cat.id, is_featured=True),
                
                # Home Accessories
                Product(name='Zenith Ceramic Vase', slug='zenith-ceramic-vase',
                       description='Handcrafted ceramic vase with modern design', 
                       price=650, material='Ceramic', category_id=home_cat.id),
                
                Product(name='Constellation Brass Candleholder', slug='constellation-brass-candleholder',
                       description='Brass candleholder with geometric patterns', 
                       price=850, material='Brass', category_id=home_cat.id),
            ]
            
            for product in sample_products:
                db.session.add(product)
            
            db.session.commit()
            print(f"✅ Created {len(sample_products)} sample products!")
            
            # Create sample images
            sample_images = [
                ProductImage(product_id=1, image_url='https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=800', is_primary=True),
                ProductImage(product_id=2, image_url='https://images.unsplash.com/photo-1599643478518-a784e5dc4c8f?w=800', is_primary=True),
                ProductImage(product_id=3, image_url='https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=800', is_primary=True),
                ProductImage(product_id=4, image_url='https://images.unsplash.com/photo-1564557287817-3785e38ec1f5?w=800', is_primary=True),
                ProductImage(product_id=5, image_url='https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=800', is_primary=True),
                ProductImage(product_id=6, image_url='https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800', is_primary=True),
                ProductImage(product_id=7, image_url='https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=800', is_primary=True),
            ]
            
            for image in sample_images:
                db.session.add(image)
            
            db.session.commit()
            print("✅ Created sample product images!")
        
        # Print status
        categories = Category.query.all()
        for cat in categories:
            count = Product.query.filter_by(category_id=cat.id).count()
            print(f"✅ {cat.name}: {count} products")
        
        featured_count = Product.query.filter_by(is_featured=True).count()
        print(f"✅ Featured products: {featured_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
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
