# routes.py (Complete version with cart quantity controls)
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import login_required, current_user, login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime
import uuid


# Create blueprints
main = Blueprint('main', __name__)
auth = Blueprint('auth', __name__)
admin = Blueprint('admin', __name__)

# ============================================================================
# MAIN ROUTES
# ============================================================================

# In routes.py, add this to the MAIN ROUTES section:

@main.route('/favicon.ico')
def favicon():
    from flask import current_app
    return current_app.send_static_file('favicon.ico')


@main.route('/')
def home():
    from models import Product, Category
    featured_products = Product.query.filter_by(is_featured=True).limit(8).all()
    categories = Category.query.all()
    return render_template('home.html', featured_products=featured_products, categories=categories)

@main.route('/category/<slug>')
def category_view(slug):
    from models import Category, Product
    category = Category.query.filter_by(slug=slug).first_or_404()
    
    # Filters
    sort_by = request.args.get('sort', 'newest')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    material = request.args.get('material')
    color = request.args.get('color')
    
    query = Product.query.filter_by(category_id=category.id)
    
    if min_price:
        query = query.filter(Product.price >= min_price)
    if max_price:
        query = query.filter(Product.price <= max_price)
    if material:
        query = query.filter(Product.material.ilike(f'%{material}%'))
    if color:
        query = query.filter(Product.color.ilike(f'%{color}%'))
    
    # Sorting
    if sort_by == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort_by == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort_by == 'bestsellers':
        query = query.filter_by(is_bestseller=True)
    else:  # newest
        query = query.order_by(Product.created_at.desc())
    
    products = query.all()
    
    # Get unique materials and colors for filters
    all_products = Product.query.filter_by(category_id=category.id).all()
    materials = list(set([p.material for p in all_products if p.material]))
    colors = list(set([p.color for p in all_products if p.color]))
    
    return render_template('category.html', category=category, products=products, 
                         materials=materials, colors=colors)

@main.route('/product/<slug>')
def product_detail(slug):
    from models import Product, Wishlist
    product = Product.query.filter_by(slug=slug).first_or_404()
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).limit(6).all()
    
    is_in_wishlist = False
    if current_user.is_authenticated:
        is_in_wishlist = Wishlist.query.filter_by(
            user_id=current_user.id, 
            product_id=product.id
        ).first() is not None
    
    return render_template('product_detail.html', product=product, 
                         related_products=related_products, is_in_wishlist=is_in_wishlist)

@main.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    from models import Product, CartItem, db
    
    product_id = request.json.get('product_id')
    quantity = request.json.get('quantity', 1)
    selected_size = request.json.get('selected_size')
    selected_color = request.json.get('selected_color')
    
    product = Product.query.get_or_404(product_id)
    
    if current_user.is_authenticated:
        # Add to database cart
        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id,
            selected_size=selected_size,
            selected_color=selected_color
        ).first()
        
        if cart_item:
            cart_item.quantity += quantity
        else:
            cart_item = CartItem(
                user_id=current_user.id,
                product_id=product_id,
                quantity=quantity,
                selected_size=selected_size,
                selected_color=selected_color
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        # ⭐ CALCULATE UPDATED CART COUNT
        cart_count = sum(item.quantity for item in CartItem.query.filter_by(user_id=current_user.id).all())
        
    else:
        # Add to session cart
        cart_items = session.get('cart_items', [])
        cart_items.append({
            'product_id': product_id,
            'quantity': quantity,
            'selected_size': selected_size,
            'selected_color': selected_color
        })
        session['cart_items'] = cart_items
        
        # ⭐ CALCULATE UPDATED CART COUNT FROM SESSION
        cart_count = sum(item['quantity'] for item in cart_items)
    
    # ⭐ RETURN THE UPDATED CART COUNT
    return jsonify({
        'success': True, 
        'message': 'Added to bag',
        'cart_count': cart_count  # This is crucial!
    })

@main.route('/cart')
def cart():
    from models import CartItem, Product
    
    cart_items = []
    total = 0
    
    if current_user.is_authenticated:
        db_cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        for item in db_cart_items:
            cart_items.append({
                'id': item.id,
                'product': item.product,
                'quantity': item.quantity,
                'selected_size': item.selected_size,
                'selected_color': item.selected_color,
                'line_total': item.product.price * item.quantity
            })
            total += item.product.price * item.quantity
    else:
        session_cart = session.get('cart_items', [])
        for item in session_cart:
            product = Product.query.get(item['product_id'])
            if product:
                line_total = product.price * item['quantity']
                cart_items.append({
                    'product': product,
                    'quantity': item['quantity'],
                    'selected_size': item['selected_size'],
                    'selected_color': item['selected_color'],
                    'line_total': line_total
                })
                total += line_total
    
    return render_template('cart.html', cart_items=cart_items, total=total)

# NEW ROUTES FOR CART QUANTITY MANAGEMENT
@main.route('/update-cart-item', methods=['POST'])
def update_cart_item():
    from models import CartItem, db
    
    data = request.get_json()
    item_id = data.get('item_id')
    quantity = data.get('quantity')
    
    if not current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'Not authenticated'})
    
    if not item_id or not quantity or quantity < 1:
        return jsonify({'success': False, 'message': 'Invalid data'})
    
    try:
        cart_item = CartItem.query.filter_by(
            id=item_id, 
            user_id=current_user.id
        ).first()
        
        if not cart_item:
            return jsonify({'success': False, 'message': 'Item not found'})
        
        cart_item.quantity = quantity
        db.session.commit()
        
        # Calculate new totals
        line_total = cart_item.product.price * cart_item.quantity
        
        # Get cart totals
        all_cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        cart_total = sum(item.product.price * item.quantity for item in all_cart_items)
        cart_count = sum(item.quantity for item in all_cart_items)
        
        return jsonify({
            'success': True,
            'line_total': line_total,
            'cart_total': cart_total,
            'cart_count': cart_count
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@main.route('/remove-from-cart', methods=['POST'])
def remove_from_cart():
    from models import CartItem, db
    
    data = request.get_json()
    item_id = data.get('item_id')
    
    if not current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'Not authenticated'})
    
    if not item_id:
        return jsonify({'success': False, 'message': 'Invalid data'})
    
    try:
        cart_item = CartItem.query.filter_by(
            id=item_id,
            user_id=current_user.id
        ).first()
        
        if not cart_item:
            return jsonify({'success': False, 'message': 'Item not found'})
        
        db.session.delete(cart_item)
        db.session.commit()
        
        # Get updated cart totals
        remaining_items = CartItem.query.filter_by(user_id=current_user.id).all()
        cart_total = sum(item.product.price * item.quantity for item in remaining_items)
        cart_count = sum(item.quantity for item in remaining_items)
        
        return jsonify({
            'success': True,
            'cart_total': cart_total,
            'cart_count': cart_count
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)})

@main.route('/checkout')
@login_required
def checkout():
    from models import CartItem
    from forms import CheckoutForm
    
    form = CheckoutForm()
    
    # Get cart items
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        flash('Your bag is empty. Discover our collections.', 'info')
        return redirect(url_for('main.home'))
    
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    shipping_cost = 0 if subtotal > 5000 else 250  # Free shipping over ₹5000
    tax_amount = subtotal * 0.18  # 18% GST
    total = subtotal + shipping_cost + tax_amount
    
    return render_template('checkout.html', form=form, cart_items=cart_items,
                         subtotal=subtotal, shipping_cost=shipping_cost,
                         tax_amount=tax_amount, total=total)

@main.route('/place-order', methods=['POST'])
@login_required
def place_order():
    from models import CartItem, Order, OrderItem, db
    from forms import CheckoutForm
    
    form = CheckoutForm()
    
    if form.validate_on_submit():
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        
        if not cart_items:
            flash('Your bag is empty.', 'error')
            return redirect(url_for('main.cart'))
        
        # Calculate totals
        subtotal = sum(item.product.price * item.quantity for item in cart_items)
        shipping_cost = 0 if subtotal > 5000 else 250
        tax_amount = subtotal * 0.18
        total = subtotal + shipping_cost + tax_amount
        
        # Create order
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        order = Order(
            order_number=order_number,
            user_id=current_user.id,
            shipping_first_name=form.first_name.data,
            shipping_last_name=form.last_name.data,
            shipping_phone=form.phone.data,
            shipping_address_line1=form.address_line1.data,
            shipping_address_line2=form.address_line2.data,
            shipping_city=form.city.data,
            shipping_postal_code=form.postal_code.data,
            shipping_country=form.country.data,
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            tax_amount=tax_amount,
            total_amount=total,
            payment_method=form.payment_method.data,
            payment_status='completed',  # Simulated
            status='confirmed'
        )
        
        db.session.add(order)
        db.session.flush()  # Get order ID
        
        # Create order items
        for cart_item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                selected_size=cart_item.selected_size,
                selected_color=cart_item.selected_color,
                unit_price=cart_item.product.price,
                total_price=cart_item.product.price * cart_item.quantity
            )
            db.session.add(order_item)
        
        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        # Simulate sending confirmation email
        print(f"ORDER CONFIRMATION EMAIL SENT TO {current_user.email}")
        print(f"Order Number: {order_number}")
        print(f"Total: ₹{total:,.2f}")
        
        flash(f'Thank you. Your order {order_number} has been placed.', 'success')
        return redirect(url_for('main.order_confirmation', order_number=order_number))
    
    return redirect(url_for('main.checkout'))

@main.route('/order-confirmation/<order_number>')
@login_required
def order_confirmation(order_number):
    from models import Order
    order = Order.query.filter_by(order_number=order_number, user_id=current_user.id).first_or_404()
    return render_template('order_confirmation.html', order=order)

@main.route('/search')
def search():
    from models import Product
    
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify([])
    
    # Search products
    products = Product.query.filter(
        Product.name.ilike(f'%{query}%') | 
        Product.description.ilike(f'%{query}%') |
        Product.material.ilike(f'%{query}%')
    ).limit(6).all()
    
    results = []
    for product in products:
        primary_image = next((img for img in product.images if img.is_primary), 
                           product.images[0] if product.images else None)
        results.append({
            'type': 'product',
            'name': product.name,
            'category': product.category.name,
            'price': product.price,
            'url': url_for('main.product_detail', slug=product.slug),
            'image': primary_image.image_url if primary_image else None
        })
    
    return jsonify(results)

# ============================================================================
# AUTH ROUTES
# ============================================================================

@auth.route('/login', methods=['GET', 'POST'])
def login():
    from models import User
    from forms import LoginForm
    
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember_me.data)
            
            # Merge session cart with user cart
            from models import CartItem, db
            session_cart = session.get('cart_items', [])
            for item in session_cart:
                existing_item = CartItem.query.filter_by(
                    user_id=user.id,
                    product_id=item['product_id'],
                    selected_size=item.get('selected_size'),
                    selected_color=item.get('selected_color')
                ).first()
                
                if existing_item:
                    existing_item.quantity += item['quantity']
                else:
                    cart_item = CartItem(
                        user_id=user.id,
                        product_id=item['product_id'],
                        quantity=item['quantity'],
                        selected_size=item.get('selected_size'),
                        selected_color=item.get('selected_color')
                    )
                    db.session.add(cart_item)
            
            session.pop('cart_items', None)
            db.session.commit()
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('auth/login.html', form=form)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    from models import User, db
    from forms import RegisterForm
    
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'error')
            return render_template('auth/register.html', form=form)
        
        user = User(
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            phone=form.phone.data,
            password_hash=generate_password_hash(form.password.data)
        )
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash('Account created successfully. Welcome to our boutique.', 'success')
        return redirect(url_for('main.home'))
    
    return render_template('auth/register.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.home'))

@auth.route('/account')
@login_required
def account():
    from models import Order
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('auth/account.html', orders=orders)

@auth.route('/my-orders')
@login_required
def my_orders():
    from models import Order
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('auth/my_orders.html', orders=orders)

@auth.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    from models import Order
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template('auth/order_detail.html', order=order)

# ============================================================================
# ADMIN ROUTES
# ============================================================================

@admin.route('/')
@login_required
def dashboard():
    from models import Product, Order, User
    
    if not current_user.is_admin:
        flash('Access denied.', 'error')
        return redirect(url_for('main.home'))
    
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_users = User.query.count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html', 
                         total_products=total_products,
                         total_orders=total_orders,
                         total_users=total_users,
                         recent_orders=recent_orders)


@main.route('/coupons')
@login_required
def coupons():
    from models import UserCoupon, Coupon
    user_coupons = UserCoupon.query.filter_by(user_id=current_user.id, used=False).all()
    available_coupons = []
    
    for uc in user_coupons:
        coupon = Coupon.query.get(uc.coupon_id)
        if coupon and coupon.is_active and (not coupon.expires_at or coupon.expires_at > datetime.utcnow()):
            available_coupons.append(coupon)
    
    return render_template('coupons.html', coupons=available_coupons)

@main.route('/apply-coupon', methods=['POST'])
@login_required
def apply_coupon():
    from models import Coupon, UserCoupon, CartItem, db
    
    coupon_code = request.form.get('coupon_code', '').strip().upper()
    coupon = Coupon.query.filter_by(code=coupon_code).first()
    
    if not coupon or not coupon.is_active or (coupon.expires_at and coupon.expires_at < datetime.utcnow()):
        flash('Invalid or expired coupon.', 'error')
        return redirect(url_for('main.cart'))
    
    user_coupon = UserCoupon.query.filter_by(user_id=current_user.id, coupon_id=coupon.id).first()
    if not user_coupon or user_coupon.used:
        flash('Coupon already used or not available.', 'error')
        return redirect(url_for('main.cart'))
    
    # Calculate cart subtotal
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    
    # Apply discount
    discount = coupon.discount_amount
    new_total = max(subtotal - discount, 0)
    
    # Mark as used
    user_coupon.used = True
    user_coupon.used_at = datetime.utcnow()
    db.session.commit()
    
    # Store applied coupon in session
    session['applied_coupon'] = {
        'code': coupon.code,
        'discount': discount,
        'description': coupon.description
    }
    
    flash(f'Coupon "{coupon.code}" applied! You saved ₹{discount:,.0f}.', 'success')
    return redirect(url_for('main.cart'))

@main.route('/remove-coupon', methods=['POST'])
@login_required
def remove_coupon():
    session.pop('applied_coupon', None)
    flash('Coupon removed.', 'info')
    return redirect(url_for('main.cart'))

@admin.route('/view-users')
def view_users():
    """View all registered users"""
    from models import User
    users = User.query.all()
    user_data = []
    for user in users:
        user_data.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'created_at': user.created_at,
            'is_active': user.is_active
        })
    return render_template('admin/users.html', users=user_data)

@admin.route('/view-orders')
def view_orders():
    """View all orders"""
    from models import Order
    orders = Order.query.all()
    return render_template('admin/orders.html', orders=orders)

@admin.route('/database-stats')
def database_stats():
    """Show database statistics"""
    from models import User, Product, Order, Category
    stats = {
        'total_users': User.query.count(),
        'total_products': Product.query.count(),
        'total_orders': Order.query.count(),
        'total_categories': Category.query.count(),
    }
    return f"""
    <h2>Antaha Database Stats</h2>
    <p>Total Users: {stats['total_users']}</p>
    <p>Total Products: {stats['total_products']}</p>
    <p>Total Orders: {stats['total_orders']}</p>
    <p>Total Categories: {stats['total_categories']}</p>
    """
