# check_current_images.py
from app import create_app
from models import Product

app = create_app()
with app.app_context():
    products = Product.query.all()
    for product in products:
        print(f"{product.slug} expects:")
        for img in product.images:
            print(f"  {img.image_url}")
