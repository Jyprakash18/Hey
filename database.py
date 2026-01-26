"""
Database operations for the Telegram subscription bot
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import motor.motor_asyncio
from umongo import Document, fields, Instance, validate
from bson import ObjectId

from config import DB_URI, DB_NAME

# Initialize database connection
instance = Instance.from_db(DB_URI, db_name=DB_NAME)

# Database Models
class UserModel(Document):
    """User model for storing user information"""
    user_id = fields.IntField(unique=True, required=True)
    username = fields.StrField(allow_none=True)
    first_name = fields.StrField(allow_none=True)
    last_name = fields.StrField(allow_none=True)
    last_seen = fields.DateTimeField(default=datetime.now)
    is_active = fields.BooleanField(default=True)
    notifications_enabled = fields.BooleanField(default=True)
    auto_renew_enabled = fields.BooleanField(default=False)
    created_at = fields.DateTimeField(default=datetime.now)
    
    class Meta:
        collection_name = "users"

class ServiceModel(Document):
    """Service model for storing subscription services"""
    service_id = fields.IntField(unique=True, required=True)
    name = fields.StrField(required=True)
    description = fields.StrField(allow_none=True)
    price = fields.IntField(required=True)
    duration_days = fields.IntField(required=True)
    group_link = fields.StrField(allow_none=True)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DateTimeField(default=datetime.now)
    
    class Meta:
        collection_name = "services"

class SubscriptionModel(Document):
    """Subscription model for storing user subscriptions"""
    user_id = fields.IntField(required=True)
    service_id = fields.IntField(required=True)
    start_date = fields.DateTimeField(default=datetime.now)
    end_date = fields.DateTimeField(required=True)
    payment_id = fields.StrField(allow_none=True)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DateTimeField(default=datetime.now)
    renewal_count = fields.IntField(default=0)
    
    class Meta:
        collection_name = "subscriptions"

class PaymentRecordModel(Document):
    """Payment record model for tracking payments"""
    payment_id = fields.StrField(unique=True, required=True)
    user_id = fields.IntField(required=True)
    service_id = fields.IntField(required=True)
    amount = fields.IntField(required=True)
    razorpay_payment_id = fields.StrField(allow_none=True)
    razorpay_order_id = fields.StrField(allow_none=True)
    status = fields.StrField(default="pending")  # pending, completed, failed, refunded
    created_at = fields.DateTimeField(default=datetime.now)
    processed_at = fields.DateTimeField(allow_none=True)
    
    class Meta:
        collection_name = "payments"

# Initialize collections
db = motor.motor_asyncio.AsyncIOMotorClient(DB_URI)[DB_NAME]

user_model = UserModel(db)
service_model = ServiceModel(db)
subscription_model = SubscriptionModel(db)
payment_model = PaymentRecordModel(db)

# Database Helper Functions

async def get_user(user_id: int) -> Optional[Dict]:
    """Get user information by user ID"""
    user = await user_model.find_one({"user_id": user_id})
    return user.dump() if user else None

async def create_user(user_id: int, username: str = None, first_name: str = None, last_name: str = None):
    """Create or update user information"""
    user_data = {
        "user_id": user_id,
        "username": username,
        "first_name": first_name,
        "last_name": last_name,
        "last_seen": datetime.now(),
        "is_active": True,
        "created_at": datetime.now()
    }
    
    await user_model.find_one_and_update(
        {"user_id": user_id},
        {"$set": user_data},
        upsert=True
    )

async def update_user_last_seen(user_id: int):
    """Update user's last seen timestamp"""
    await user_model.update_one(
        {"user_id": user_id},
        {"$set": {"last_seen": datetime.now()}}
    )

async def get_services() -> List[Dict]:
    """Get all active services"""
    services = await service_model.find({"is_active": True}).to_list(None)
    return [service.dump() for service in services]

async def get_service_by_id(service_id: int) -> Optional[Dict]:
    """Get service information by service ID"""
    service = await service_model.find_one({"service_id": service_id, "is_active": True})
    return service.dump() if service else None

async def create_service(service_id: int, name: str, price: int, duration_days: int, 
                        description: str = None, group_link: str = None):
    """Create a new service"""
    service_data = {
        "service_id": service_id,
        "name": name,
        "description": description,
        "price": price,
        "duration_days": duration_days,
        "group_link": group_link,
        "is_active": True,
        "created_at": datetime.now()
    }
    
    await service_model.insert(service_data)
    return service_data

async def get_user_subscriptions(user_id: int) -> List[Dict]:
    """Get all active subscriptions for a user"""
    subscriptions = await subscription_model.find({
        "user_id": user_id,
        "is_active": True
    }).to_list(None)
    
    return [sub.dump() for sub in subscriptions]

async def get_subscription(user_id: int, service_id: int) -> Optional[Dict]:
    """Get specific subscription for user and service"""
    subscription = await subscription_model.find_one({
        "user_id": user_id,
        "service_id": service_id,
        "is_active": True
    })
    return subscription.dump() if subscription else None

async def add_subscription(user_id: int, service_id: int, duration_days: int, 
                          payment_id: str = None) -> Dict:
    """Add a new subscription for user"""
    start_date = datetime.now()
    end_date = start_date + timedelta(days=duration_days)
    
    subscription_data = {
        "user_id": user_id,
        "service_id": service_id,
        "start_date": start_date,
        "end_date": end_date,
        "payment_id": payment_id,
        "is_active": True,
        "created_at": datetime.now(),
        "renewal_count": 0
    }
    
    # Check if subscription already exists and update instead
    existing_sub = await get_subscription(user_id, service_id)
    if existing_sub:
        await subscription_model.update_one(
            {"user_id": user_id, "service_id": service_id, "is_active": True},
            {"$set": {"end_date": end_date, "renewal_count": existing_sub.get("renewal_count", 0) + 1}}
        )
        return subscription_data
    
    await subscription_model.insert(subscription_data)
    return subscription_data

async def remove_subscription(user_id: int, service_id: int):
    """Remove/deactivate a user's subscription"""
    await subscription_model.update_many(
        {"user_id": user_id, "service_id": service_id},
        {"$set": {"is_active": False}}
    )

async def update_subscription(user_id: int, service_id: int, duration_days: int):
    """Update subscription by extending end date"""
    current_sub = await get_subscription(user_id, service_id)
    
    if current_sub:
        new_end_date = datetime.now() + timedelta(days=duration_days)
        await subscription_model.update_one(
            {"user_id": user_id, "service_id": service_id, "is_active": True},
            {
                "$set": {"end_date": new_end_date},
                "$inc": {"renewal_count": 1}
            }
        )
        return True
    return False

async def get_expired_subscriptions():
    """Get all expired subscriptions"""
    now = datetime.now()
    subscriptions = await subscription_model.find({
        "is_active": True,
        "end_date": {"$lt": now}
    }).to_list(None)
    
    return [sub.dump() for sub in subscriptions]

async def cleanup_expired_subscriptions():
    """Clean up expired subscriptions"""
    now = datetime.now()
    await subscription_model.update_many(
        {
            "is_active": True,
            "end_date": {"$lt": now}
        },
        {"$set": {"is_active": False}}
    )

async def get_all_users_with_active_subs() -> List[Dict]:
    """Get all users with their active subscriptions"""
    pipeline = [
        {"$match": {"is_active": True}},
        {"$lookup": {
            "from": "subscriptions",
            "localField": "user_id", 
            "foreignField": "user_id",
            "as": "subscriptions"
        }},
        {"$match": {"subscriptions": {"$elemMatch": {"is_active": True}}}}
    ]
    
    users = await user_model.aggregate(pipeline).to_list(None)
    return [user.dump() if hasattr(user, 'dump') else user for user in users]

async def get_subscription_stats() -> Dict:
    """Get subscription statistics"""
    total_users = await user_model.count_documents({"is_active": True})
    total_subscriptions = await subscription_model.count_documents({"is_active": True})
    active_subscriptions = await subscription_model.count_documents({
        "is_active": True,
        "end_date": {"$gt": datetime.now()}
    })
    
    # Get most popular services
    service_pipeline = [
        {"$match": {"is_active": True}},
        {"$group": {"_id": "$service_id", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    
    popular_services = await subscription_model.aggregate(service_pipeline).to_list(None)
    
    return {
        "total_users": total_users,
        "total_subscriptions": total_subscriptions,
        "active_subscriptions": active_subscriptions,
        "popular_services": [s["_id"] for s in popular_services]
    }

async def create_payment_record(payment_id: str, user_id: int, service_id: int, 
                               amount: int, razorpay_payment_id: str = None,
                               razorpay_order_id: str = None) -> Dict:
    """Create a payment record"""
    payment_data = {
        "payment_id": payment_id,
        "user_id": user_id,
        "service_id": service_id,
        "amount": amount,
        "razorpay_payment_id": razorpay_payment_id,
        "razorpay_order_id": razorpay_order_id,
        "status": "pending",
        "created_at": datetime.now()
    }
    
    await payment_model.insert(payment_data)
    return payment_data

async def update_payment_status(payment_id: str, status: str):
    """Update payment status"""
    update_data = {"status": status}
    if status in ["completed", "failed"]:
        update_data["processed_at"] = datetime.now()
    
    await payment_model.update_one(
        {"payment_id": payment_id},
        {"$set": update_data}
    )

async def get_payment_by_razorpay_id(razorpay_payment_id: str) -> Optional[Dict]:
    """Get payment record by Razorpay payment ID"""
    payment = await payment_model.find_one({"razorpay_payment_id": razorpay_payment_id})
    return payment.dump() if payment else None

# Initialize default services if they don't exist
async def initialize_default_services():
    """Initialize default services if database is empty"""
    existing_services = await get_services()
    
    if not existing_services:
        default_services = [
            {
                "service_id": 1,
                "name": "Premium Access",
                "description": "Full access to premium content and features",
                "price": 99,
                "duration_days": 30,
                "group_link": "https://t.me/premium_group"
            },
            {
                "service_id": 2,
                "name": "VIP Group",
                "description": "Exclusive VIP group access with priority support",
                "price": 199,
                "duration_days": 30,
                "group_link": "https://t.me/vip_group"
            },
            {
                "service_id": 3,
                "name": "Elite Service",
                "description": "All premium features with elite community access",
                "price": 299,
                "duration_days": 30,
                "group_link": "https://t.me/elite_group"
            }
        ]
        
        for service in default_services:
            await create_service(**service)
        
        print("✅ Default services initialized")

# Database connection health check
async def check_db_connection():
    """Check database connection health"""
    try:
        await db.admin.command('ping')
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False