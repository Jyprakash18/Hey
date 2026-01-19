import asyncio
import time
from datetime import datetime, timedelta
from database.database import (
    get_all_subscriptions,
    delete_subscription,
    get_service,
    get_user_subscriptions
)
from config import LOGGER
from helper_func import format_remaining_time


async def check_expiring_subscriptions(client, hours_before: int = 24):
    """
    Check for subscriptions expiring soon and send reminders
    
    Args:
        client: Pyrogram client instance
        hours_before: Hours before expiry to send reminder
    """
    try:
        current_time = time.time()
        reminder_threshold = current_time + (hours_before * 3600)
        
        subscriptions = await get_all_subscriptions()
        
        for subscription in subscriptions:
            if current_time < subscription.expiry < reminder_threshold:
                service = await get_service(subscription.service_id)
                
                if service:
                    time_left = subscription.expiry - current_time
                    time_diff = timedelta(seconds=time_left)
                    time_str = format_remaining_time(time_diff)
                    
                    try:
                        await client.send_message(
                            subscription.user_id,
                            f"<b>⏰ Subscription Expiring Soon!\n\n"
                            f"🎯 Service: {service.service_name}\n"
                            f"⌛ Expires in: {time_str}\n\n"
                            f"Use /buyservice to renew your subscription and continue enjoying the service!</b>"
                        )
                        LOGGER(__name__).info(
                            f"Sent expiry reminder to user {subscription.user_id}"
                        )
                    except Exception as e:
                        LOGGER(__name__).error(
                            f"Error sending reminder to {subscription.user_id}: {str(e)}"
                        )
    
    except Exception as e:
        LOGGER(__name__).error(f"Error checking expiring subscriptions: {str(e)}")


async def cleanup_expired_subscriptions():
    """
    Remove expired subscriptions from database
    """
    try:
        current_time = time.time()
        subscriptions = await get_all_subscriptions()
        
        expired_count = 0
        for subscription in subscriptions:
            if subscription.expiry < current_time:
                await delete_subscription(subscription.pk)
                expired_count += 1
                LOGGER(__name__).info(
                    f"Cleaned up expired subscription for user {subscription.user_id}"
                )
        
        if expired_count > 0:
            LOGGER(__name__).info(f"Cleaned up {expired_count} expired subscriptions")
    
    except Exception as e:
        LOGGER(__name__).error(f"Error cleaning up expired subscriptions: {str(e)}")


async def subscription_renewal_reminder_task(client):
    """
    Background task to send subscription renewal reminders
    Runs every 6 hours
    """
    LOGGER(__name__).info("Starting subscription renewal reminder task...")
    
    while True:
        await asyncio.sleep(21600)
        
        try:
            await check_expiring_subscriptions(client, hours_before=24)
        except Exception as e:
            LOGGER(__name__).error(f"Error in renewal reminder task: {str(e)}")


async def subscription_cleanup_task():
    """
    Background task to clean up expired subscriptions
    Runs every hour
    """
    LOGGER(__name__).info("Starting subscription cleanup task...")
    
    while True:
        await asyncio.sleep(3600)
        
        try:
            await cleanup_expired_subscriptions()
        except Exception as e:
            LOGGER(__name__).error(f"Error in cleanup task: {str(e)}")


async def daily_stats_task(client, admin_id: int):
    """
    Send daily statistics to admin
    Runs once per day at midnight
    
    Args:
        client: Pyrogram client instance
        admin_id: Admin user ID to send stats to
    """
    LOGGER(__name__).info("Starting daily stats task...")
    
    while True:
        now = datetime.now()
        tomorrow = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        seconds_until_midnight = (tomorrow - now).total_seconds()
        
        await asyncio.sleep(seconds_until_midnight)
        
        try:
            from database.database import (
                get_total_users_count,
                get_total_services_count,
                get_total_subscriptions_count
            )
            
            total_users = await get_total_users_count()
            total_services = await get_total_services_count()
            total_subscriptions = await get_total_subscriptions_count()
            
            stats_text = f"""<b>📊 Daily Statistics Report
            
📅 Date: {datetime.now().strftime('%Y-%m-%d')}

👥 Total Users: {total_users}
📦 Total Services: {total_services}
📋 Active Subscriptions: {total_subscriptions}</b>"""
            
            await client.send_message(admin_id, stats_text)
            
            LOGGER(__name__).info("Sent daily stats report")
        
        except Exception as e:
            LOGGER(__name__).error(f"Error in daily stats task: {str(e)}")


def start_scheduled_tasks(client, admin_id: int = None):
    """
    Start all scheduled background tasks
    
    Args:
        client: Pyrogram client instance
        admin_id: Admin user ID for daily stats (optional)
    """
    asyncio.create_task(subscription_renewal_reminder_task(client))
    asyncio.create_task(subscription_cleanup_task())
    
    if admin_id:
        asyncio.create_task(daily_stats_task(client, admin_id))
    
    LOGGER(__name__).info("All scheduled tasks started")
