# update_database_images.py
from app import create_app
from models import db, Product, ProductImage

app = create_app()

with app.app_context():
    # Your actual products and your image files
    image_updates = {
        # 'luna-signet-ring': '/static/images/products/luna-signet-ring.jpg',
        # 'aria-chain-necklace': '/static/images/products/aria-chain-necklace.jpg',
        # 'celestial-ear-studs': '/static/images/products/celestial-ear-studs.jpg',
        'compass-wool-coat': '/static/images/products/Kurti(Main).png',
        # 'meridian-silk-blouse': '/static/images/products/meridian-silk-blouse.jpg',
        # 'zenith-ceramic-vase': '/static/images/products/zenith-ceramic-vase.jpg',
        # 'constellation-brass-candleholder': '/static/images/products/constellation-brass-candleholder.jpg'
    }
    
    print("Updating product images in database...")
    print("-" * 50)
    
    for slug, new_image_url in image_updates.items():
        product = Product.query.filter_by(slug=slug).first()
        if product:
            if product.images:
                # Update existing first image
                old_url = product.images[0].image_url
                product.images[0].image_url = new_image_url
                print(f"✅ Updated {product.name}")
                print(f"   FROM: {old_url}")
                print(f"   TO:   {new_image_url}")
            else:
                # Create new image if none exists
                new_image = ProductImage(
                    product_id=product.id,
                    image_url=new_image_url,
                    alt_text=f"{product.name} main view",
                    is_primary=True
                )
                db.session.add(new_image)
                print(f"✅ Added new image for {product.name}")
        else:
            print(f"❌ Product not found: {slug}")
        print("-" * 30)
    
    try:
        db.session.commit()
        print("\n🎉 Database updated successfully!")
        print("Now restart your Flask app: python app.py")
        print("Then clear browser cache and check your products!")
    except Exception as e:
        print(f"❌ Error updating database: {e}")
        db.session.rollback()
