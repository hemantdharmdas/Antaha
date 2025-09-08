# seed.py (Updated with Unsplash images)
from app import create_app
from models import db, User, Category, Product, ProductImage
from werkzeug.security import generate_password_hash
import json

def create_seed_data():
    app = create_app()
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()
        
        print("Creating categories...")
        
        # Create categories with Unsplash images
        categories = [
            {
                'name': 'Jewellery',
                'slug': 'jewellery',
                'description': 'Handcrafted pieces that celebrate modern elegance and timeless craftsmanship.',
                'image_url': 'https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=800&q=80'
            },
            {
                'name': 'Clothing',
                'slug': 'clothing', 
                'description': 'Refined garments designed for the contemporary lifestyle.',
                'image_url': 'https://images.unsplash.com/photo-1445205170230-053b83016050?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=800&q=80'
            },
            {
                'name': 'Home Accessories',
                'slug': 'home-accessories',
                'description': 'Curated objects that transform spaces into sanctuaries.',
                'image_url': 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=800&q=80'
            }
        ]
        
        category_objects = {}
        for cat_data in categories:
            category = Category(**cat_data)
            db.session.add(category)
            db.session.flush()
            category_objects[cat_data['slug']] = category
        
        print("Creating products...")
        
        # Jewellery products
        jewellery_products = [
            {
                'name': 'Luna Signet Ring',
                'slug': 'luna-signet-ring',
                'tagline': 'Hand-polished contours meet modern restraint.',
                'description': 'A contemporary interpretation of the classic signet, featuring smooth curves and subtle engravings that catch light with every gesture.',
                'price': 28500.00,
                'material': '18k Gold',
                'color': 'Yellow Gold',
                'care_instructions': 'Clean with soft cloth. Store separately to prevent scratching.',
                'country_origin': 'India',
                'weight': '8.5g',
                'sku': 'JWL-LSR-001',
                'stock_quantity': 12,
                'is_featured': True,
                'is_bestseller': True,
                'size_options': json.dumps(['6', '7', '8', '9', '10'])
            },
            {
                'name': 'Aria Chain Necklace',
                'slug': 'aria-chain-necklace',
                'tagline': 'Delicate links create an effortless silhouette.',
                'description': 'An understated chain that layers beautifully or stands alone as a statement of refined taste.',
                'price': 45200.00,
                'material': '18k Gold',
                'color': 'Rose Gold',
                'care_instructions': 'Avoid contact with perfumes and chemicals.',
                'country_origin': 'India',
                'weight': '12.3g',
                'sku': 'JWL-ACN-002',
                'stock_quantity': 8,
                'is_featured': True,
                'size_options': json.dumps(['16"', '18"', '20"'])
            },
            {
                'name': 'Celestial Ear Studs',
                'slug': 'celestial-ear-studs',
                'tagline': 'Minimalist geometry inspired by cosmic forms.',
                'description': 'Precision-cut diamonds set in geometric frameworks that capture and reflect light like distant stars.',
                'price': 35750.00,
                'material': '18k White Gold, Diamonds',
                'color': 'White Gold',
                'care_instructions': 'Professional cleaning recommended every 6 months.',
                'country_origin': 'India',
                'weight': '3.2g (pair)',
                'sku': 'JWL-CES-003',
                'stock_quantity': 15,
                'is_bestseller': True
            }
        ]

        # Clothing products  
        clothing_products = [
            {
                'name': 'Meridian Silk Blouse',
                'slug': 'meridian-silk-blouse',
                'tagline': 'Fluid lines that move with purpose.',
                'description': 'Cut from lustrous silk with considered details that elevate the everyday wardrobe.',
                'price': 18500.00,
                'material': 'Mulberry Silk',
                'color': 'Ivory',
                'care_instructions': 'Dry clean only. Iron on low heat.',
                'country_origin': 'India',
                'sku': 'CLT-MSB-001',
                'stock_quantity': 20,
                'is_featured': True,
                'size_options': json.dumps(['XS', 'S', 'M', 'L', 'XL'])
            },
            {
                'name': 'Compass Wool Coat',
                'slug': 'compass-wool-coat',
                'tagline': 'Architectural tailoring meets seasonal comfort.',
                'description': 'A structured silhouette crafted from premium wool, designed for the modern traveler.',
                'price': 45800.00,
                'material': 'Merino Wool',
                'color': 'Charcoal',
                'care_instructions': 'Professional cleaning only. Store on padded hangers.',
                'country_origin': 'India',
                'sku': 'CLT-CWC-002',
                'stock_quantity': 12,
                'is_bestseller': True,
                'size_options': json.dumps(['XS', 'S', 'M', 'L', 'XL'])
            }
        ]

        # Home accessories products
        home_products = [
            {
                'name': 'Zenith Ceramic Vase',
                'slug': 'zenith-ceramic-vase',
                'tagline': 'Sculptural forms that celebrate emptiness.',
                'description': 'Hand-thrown ceramic piece with organic curves that transform any space into a gallery.',
                'price': 8500.00,
                'material': 'Ceramic',
                'color': 'Matte White',
                'care_instructions': 'Dust with soft cloth. Avoid dropping.',
                'country_origin': 'Japan',
                'weight': '1.2kg',
                'sku': 'HOM-ZCV-001',
                'stock_quantity': 15,
                'is_featured': True
            },
            {
                'name': 'Constellation Brass Candleholder',
                'slug': 'constellation-brass-candleholder',
                'tagline': 'Light becomes architecture.',
                'description': 'Geometric brass forms that cast intricate shadows, creating intimate atmospheres for contemplation.',
                'price': 6800.00,
                'material': 'Solid Brass',
                'color': 'Antique Brass',
                'care_instructions': 'Polish with brass cleaner. Develop natural patina over time.',
                'country_origin': 'India',
                'weight': '800g',
                'sku': 'HOM-CBC-002',
                'stock_quantity': 22,
                'is_bestseller': True
            }
        ]
        
        # Add all products with Unsplash images
        all_products = [
            (jewellery_products, 'jewellery', [
                'https://images.unsplash.com/photo-1515562141207-7a88fb7ce338?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1602173574767-37ac01994b2a?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1596944946269-25bf08d34b1d?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80'
            ]),
            (clothing_products, 'clothing', [
                'https://images.unsplash.com/photo-1445205170230-053b83016050?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1434389677669-e08b4cac3105?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1516762689617-e1cffcef479d?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80'
            ]),
            (home_products, 'home-accessories', [
                'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80',
                'https://images.unsplash.com/photo-1594736797933-d0401ba6fe65?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80'
            ])
        ]
        
        for products, category_slug, image_urls in all_products:
            category = category_objects[category_slug]
            for i, product_data in enumerate(products):
                product_data['category_id'] = category.id
                product = Product(**product_data)
                db.session.add(product)
                db.session.flush()
                
                # Add product images from Unsplash
                for j, img_url in enumerate(image_urls):
                    image = ProductImage(
                        product_id=product.id,
                        image_url=img_url,
                        is_primary=(j == 0),
                        order_index=j,
                        alt_text=f'{product.name} {"main" if j == 0 else "detail"} view'
                    )
                    db.session.add(image)
        
        print("Creating admin user...")
        
        # Create admin user
        admin_user = User(
            email='admin@luxuryboutique.com',
            first_name='Admin',
            last_name='User',
            password_hash=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin_user)
        
        # Create regular test user
        test_user = User(
            email='test@example.com',
            first_name='Test',
            last_name='User',
            password_hash=generate_password_hash('test123')
        )
        db.session.add(test_user)
        
        db.session.commit()
        
        print("Seed data created successfully!")
        print("Admin login: admin@luxuryboutique.com / admin123")
        print("Test user login: test@example.com / test123")

if __name__ == '__main__':
    create_seed_data()
