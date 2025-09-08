# create_sample_coupons.py
from app import create_app
from models import db, Coupon, UserCoupon, User
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Create sample coupons
    coupon1 = Coupon(
        code='WELCOME10',
        description='Welcome discount for new customers',
        discount_amount=100.0,
        is_active=True,
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    
    coupon2 = Coupon(
        code='SAVE50',
        description='Save ₹50 on your purchase',
        discount_amount=50.0,
        is_active=True,
        expires_at=datetime.utcnow() + timedelta(days=15)
    )
    
    db.session.add(coupon1)
    db.session.add(coupon2)
    db.session.commit()
    
    # Assign coupons to first user
    user = User.query.first()
    if user:
        user_coupon1 = UserCoupon(user_id=user.id, coupon_id=coupon1.id)
        user_coupon2 = UserCoupon(user_id=user.id, coupon_id=coupon2.id)
        
        db.session.add(user_coupon1)
        db.session.add(user_coupon2)
        db.session.commit()
        
        print(f"Sample coupons created and assigned to user: {user.email}")
