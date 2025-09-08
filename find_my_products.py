# find_my_products.py
from app import create_app
from models import Product

app = create_app()

with app.app_context():
    products = Product.query.all()
    print("Your actual products:")
    print("-" * 50)
    for product in products:
        print(f"Slug: {product.slug}")
        print(f"Name: {product.name}")
        print(f"Current Image: {product.images[0].image_url if product.images else 'No image'}")
        print("-" * 50)
