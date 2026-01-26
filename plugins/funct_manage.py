"""
Function management for subscription operations
"""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

from database import (
    get_all_users_with_active_subs, cleanup_expired_subscriptions,
    get_subscription_stats, get_user_by_id
)

LOGGER = logging.getLogger(__name__)

async def remove_from_db(client) -> None:
    """Remove expired subscriptions and notify users"""
    try:
        # Clean up expired subscriptions
        await cleanup_expired_subscriptions()
        
        # Get expired subscriptions for notifications
        expired_subs = await get_expired_subscriptions()
        
        # Send notifications to users with expired subscriptions
        for sub in expired_subs:
            try:
                await client.send_message(
                    sub['user_id'],
                    """⏰ **Subscription Expired**

Your subscription has expired. Don't worry - you can easily renew it!

💡 **Next Steps:**
• View plans: /plans
• Renew subscription: /mysub
• Contact support: /help

📞 **Need Help?** Contact our support team anytime!""",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("💎 View Plans", callback_data="plans")],
                        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
                    ])
                )
            except Exception as e:
                LOGGER.warning(f"Could not notify user {sub['user_id']}: {e}")
        
        if expired_subs:
            LOGGER.info(f"Cleaned up {len(expired_subs)} expired subscriptions")
        
    except Exception as e:
        LOGGER.error(f"Error in remove_from_db: {e}")

async def get_expired_subscriptions() -> List[Dict]:
    """Get expired subscriptions that need cleanup"""
    from database import get_expired_subscriptions
    return await get_expired_subscriptions()

async def get_active_user_count() -> int:
    """Get count of active users with subscriptions"""
    try:
        users = await get_all_users_with_active_subs()
        return len(users)
    except Exception as e:
        LOGGER.error(f"Error getting active user count: {e}")
        return 0

async def get_service_analytics() -> Dict:
    """Get analytics data for admin dashboard"""
    try:
        stats = await get_subscription_stats()
        active_users = await get_active_user_count()
        
        # Calculate additional metrics
        total_revenue = 0
        # This would need to be calculated based on actual payment data
        
        return {
            "active_users": active_users,
            "total_subscriptions": stats.get("total_subscriptions", 0),
            "popular_services": stats.get("popular_services", []),
            "total_revenue": total_revenue,
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        LOGGER.error(f"Error getting service analytics: {e}")
        return {}

async def broadcast_message(client, message: str, admin_id: int) -> Dict:
    """Send broadcast message to all active users"""
    try:
        users = await get_all_users_with_active_subs()
        
        success_count = 0
        failed_count = 0
        
        for user in users:
            try:
                await client.send_message(
                    user['user_id'],
                    f"""📢 **Broadcast Message**

{message}

---
💡 **Need Help?** Use /help to get assistance!"""
                )
                success_count += 1
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.1)
                
            except Exception as e:
                LOGGER.warning(f"Failed to send broadcast to user {user['user_id']}: {e}")
                failed_count += 1
        
        return {
            "total_users": len(users),
            "success_count": success_count,
            "failed_count": failed_count,
            "status": "completed"
        }
        
    except Exception as e:
        LOGGER.error(f"Error in broadcast_message: {e}")
        return {
            "total_users": 0,
            "success_count": 0,
            "failed_count": 0,
            "status": "failed",
            "error": str(e)
        }

async def validate_user_subscription(user_id: int, service_id: int) -> bool:
    """Validate if user has valid subscription for service"""
    try:
        from database import get_subscription
        subscription = await get_subscription(user_id, service_id)
        
        if not subscription:
            return False
        
        # Check if subscription is still active and not expired
        end_date = subscription.get('end_date')
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        
        return end_date > datetime.now()
        
    except Exception as e:
        LOGGER.error(f"Error validating subscription for user {user_id}: {e}")
        return False

async def generate_user_report(user_id: int) -> Dict:
    """Generate comprehensive user report for admin"""
    try:
        user = await get_user_by_id(user_id)
        if not user:
            return {"error": "User not found"}
        
        from database import get_user_subscriptions, get_subscription_stats
        
        subscriptions = await get_user_subscriptions(user_id)
        stats = await get_subscription_stats()
        
        # Calculate user metrics
        total_spent = sum(sub.get('amount', 0) for sub in subscriptions)
        days_since_joined = (datetime.now() - user.get('created_at', datetime.now())).days
        
        return {
            "user_info": user,
            "subscriptions": subscriptions,
            "total_spent": total_spent,
            "days_since_joined": days_since_joined,
            "subscription_count": len(subscriptions),
            "is_premium_user": len(subscriptions) > 1,
            "last_activity": user.get('last_seen'),
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        LOGGER.error(f"Error generating user report for {user_id}: {e}")
        return {"error": str(e)}

async def remove_expired_subscriptions():
    """Remove expired subscriptions from database"""
    try:
        await cleanup_expired_subscriptions()
        LOGGER.info("Expired subscriptions cleanup completed")
    except Exception as e:
        LOGGER.error(f"Error cleaning expired subscriptions: {e}")

# Admin utility functions
async def get_admin_stats() -> Dict:
    """Get comprehensive admin statistics"""
    try:
        stats = await get_subscription_stats()
        analytics = await get_service_analytics()
        active_users = await get_active_user_count()
        
        return {
            "subscriptions": stats,
            "analytics": analytics,
            "active_users": active_users,
            "system_health": {
                "database": "connected",
                "bot_status": "running",
                "last_cleanup": datetime.now().isoformat()
            }
        }
    except Exception as e:
        LOGGER.error(f"Error getting admin stats: {e}")
        return {"error": str(e)}

# Payment processing helpers
async def process_payment_success(user_id: int, service_id: int, payment_data: Dict) -> bool:
    """Process successful payment and create subscription"""
    try:
        from database import add_subscription, update_payment_status
        
        # Create subscription
        await add_subscription(
            user_id=user_id,
            service_id=service_id,
            duration_days=payment_data.get('duration_days', 30),
            payment_id=payment_data.get('payment_id')
        )
        
        # Update payment status
        if 'razorpay_payment_id' in payment_data:
            await update_payment_status(payment_data['razorpay_payment_id'], 'completed')
        
        # Send confirmation to user
        LOGGER.info(f"Payment processed successfully for user {user_id}, service {service_id}")
        return True
        
    except Exception as e:
        LOGGER.error(f"Error processing payment for user {user_id}: {e}")
        return False