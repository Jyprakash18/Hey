from aiohttp import web
import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional

from config import DB_URI, DB_NAME, BASE_URL
from motor.motor_asyncio import AsyncIOMotorDatabase
from umongo import Document, fields, Instance

# Initialize database connection
instance = Instance.from_db(DB_URI, db_name=DB_NAME)

# Database Models for webhooks
class PaymentWebhook(Document):
    razorpay_payment_id = fields.StrField(unique=True)
    razorpay_payment_link_id = fields.StrField(allow_none=True)
    razorpay_payment_link_status = fields.StrField(allow_none=True)
    user_id = fields.IntField(required=True)
    service_id = fields.IntField(required=True)
    amount = fields.IntField(required=True)
    created_at = fields.DateTimeField(default=datetime.now)
    processed = fields.BooleanField(default=False)
    
    class Meta:
        collection_name = "payment_webhooks"

# Initialize collection
db = AsyncIOMotorDatabase(DB_URI, db_name=DB_NAME)
payment_webhook_model = PaymentWebhook(db)

async def create_payment_webhook(payment_data: dict, user_id: int, service_id: int, amount: int):
    """Create a payment webhook record"""
    webhook_data = {
        "razorpay_payment_id": payment_data.get("razorpay_payment_id"),
        "razorpay_payment_link_id": payment_data.get("razorpay_payment_link_id"),
        "razorpay_payment_link_status": payment_data.get("razorpay_payment_link_status"),
        "user_id": user_id,
        "service_id": service_id,
        "amount": amount,
        "created_at": datetime.now(),
        "processed": False
    }
    
    return await payment_webhook_model.insert(webhook_data)

async def process_payment_webhook(payment_id: str):
    """Process a payment webhook and create subscription"""
    webhook = await payment_webhook_model.find_one({"razorpay_payment_id": payment_id})
    
    if not webhook or webhook.processed:
        return False
    
    # Mark as processed
    await payment_webhook_model.update(
        {"_id": webhook.id},
        {"$set": {"processed": True}}
    )
    
    # Create subscription (this would integrate with the main subscription system)
    # This is a placeholder - you'd integrate with your existing subscription logic
    
    return True

# Web server handlers
async def root_handler(request):
    """Handle root endpoint - redirect to Telegram channel or main info"""
    return web.Response(
        text="""
        🤖 **Telegram Subscription Bot**
        
        📱 **Get started:** 
        • Add bot to Telegram: https://t.me/your_bot_username
        • Send /start to begin
        
        💎 **Features:**
        • Premium subscription services
        • Secure payment processing via Razorpay
        • Automated invite link generation
        • 24/7 support
        
        ⚡️ **Powered by:** Premium Bot Services
        """,
        content_type="text/markdown",
        status=200
    )

async def payment_success_handler(request):
    """Handle Razorpay payment success webhook"""
    try:
        # Get webhook data
        data = await request.json()
        
        # Log the webhook data
        print(f"📨 Payment webhook received: {data}")
        
        # Extract payment information
        razorpay_payment_id = data.get("payload", {}).get("payment", {}).get("entity", {}).get("id")
        razorpay_payment_link_status = data.get("payload", {}).get("payment_link", {}).get("entity", {}).get("status")
        razorpay_payment_link_id = data.get("payload", {}).get("payment_link", {}).get("entity", {}).get("id")
        
        if not razorpay_payment_id:
            return web.Response(text="Missing payment ID", status=400)
        
        # Check payment status
        if razorpay_payment_link_status == "paid":
            # Process the successful payment
            # In a real implementation, you'd:
            # 1. Verify the payment with Razorpay API
            # 2. Extract user_id and service_id from your database or payment link metadata
            # 3. Create subscription in database
            # 4. Send confirmation message to user
            
            # Placeholder implementation
            print(f"✅ Payment successful: {razorpay_payment_id}")
            
            # Redirect to success page
            return web.HTTPFound(location=f"{BASE_URL}payment-success")
        else:
            print(f"❌ Payment not successful: {razorpay_payment_link_status}")
            return web.Response(text="Payment not successful", status=400)
            
    except Exception as e:
        print(f"❌ Error processing webhook: {e}")
        return web.Response(text="Internal server error", status=500)

async def payment_success_page(request):
    """Serve payment success page"""
    return web.Response(
        text="""
        🎉 **Payment Successful!**
        
        ✅ **Your payment has been processed successfully!**
        
        📱 **Next Steps:**
        • Return to Telegram bot
        • Use /menu to generate your invite link
        • Start enjoying your premium services!
        
        💡 **Need Help?**
        • Contact support via the bot
        • Use /mysub to check your subscriptions
        
        ⚡️ Thank you for choosing our premium services!
        """,
        content_type="text/markdown",
        status=200
    )

async def payment_failed_page(request):
    """Serve payment failed page"""
    return web.Response(
        text="""
        ❌ **Payment Failed**
        
        🚫 **Your payment was not completed successfully.**
        
        📱 **What to do next:**
        • Return to Telegram bot
        • Try purchasing again using /plans
        • Contact support if problem persists
        
        💡 **Common Issues:**
        • Insufficient balance
        • Card declined
        • Network error
        
        📞 **Need Help?**
        Contact our support team through the bot!
        """,
        content_type="text/markdown", 
        status=200
    )

async def webhook_handler(request):
    """Generic webhook handler for testing"""
    try:
        data = await request.json()
        print(f"🔗 Generic webhook received: {data}")
        return web.Response(text="Webhook received", status=200)
    except Exception as e:
        print(f"❌ Error in webhook handler: {e}")
        return web.Response(text="Error", status=500)

async def health_check(request):
    """Health check endpoint"""
    return web.json_response({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Telegram Subscription Bot"
    })

async def create_app():
    """Create and configure the aiohttp application"""
    app = web.Application()
    
    # Add routes
    app.router.add_get('/', root_handler)
    app.router.add_get('/health', health_check)
    app.router.add_post('/payment-success', payment_success_handler)
    app.router.add_get('/payment-success', payment_success_page)
    app.router.add_get('/payment-failed', payment_failed_page)
    app.router.add_post('/webhook', webhook_handler)
    
    return app

async def web_server():
    """Get the web application for the bot"""
    return await create_app()