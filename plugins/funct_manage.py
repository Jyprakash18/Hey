import asyncio
import time
from pyrogram.errors import UserNotParticipant, ChatAdminRequired, FloodWait
from database.database import get_all_subscriptions, delete_subscription, get_service
from config import LOGGER


async def remove_expired_subscriptions():
    print("Starting expired subscriptions removal task...")
    
    while True:
        await asyncio.sleep(3600)
        
        try:
            current_time = time.time()
            subscriptions = await get_all_subscriptions()
            
            expired_count = 0
            for subscription in subscriptions:
                if subscription.expiry < current_time:
                    await delete_subscription(subscription.pk)
                    expired_count += 1
                    LOGGER(__name__).info(
                        f"Removed expired subscription for user {subscription.user_id}"
                    )
            
            if expired_count > 0:
                LOGGER(__name__).info(f"Removed {expired_count} expired subscriptions")
            
        except Exception as e:
            LOGGER(__name__).error(f"Error removing expired subscriptions: {str(e)}")


async def remove_from_db(client):
    try:
        current_time = time.time()
        subscriptions = await get_all_subscriptions()
        
        for subscription in subscriptions:
            if subscription.expiry < current_time:
                service = await get_service(subscription.service_id)
                
                if service:
                    for group_id in service.group_ids:
                        try:
                            await client.ban_chat_member(
                                chat_id=group_id,
                                user_id=subscription.user_id
                            )
                            
                            await asyncio.sleep(1)
                            
                            await client.unban_chat_member(
                                chat_id=group_id,
                                user_id=subscription.user_id
                            )
                            
                            LOGGER(__name__).info(
                                f"Removed user {subscription.user_id} from group {group_id}"
                            )
                        except UserNotParticipant:
                            LOGGER(__name__).info(
                                f"User {subscription.user_id} not in group {group_id}"
                            )
                        except ChatAdminRequired:
                            LOGGER(__name__).warning(
                                f"Bot lacks admin privileges in group {group_id}"
                            )
                        except FloodWait as e:
                            LOGGER(__name__).warning(f"FloodWait: sleeping for {e.value} seconds")
                            await asyncio.sleep(e.value)
                        except Exception as e:
                            LOGGER(__name__).error(
                                f"Error removing user from group: {str(e)}"
                            )
                
                await delete_subscription(subscription.pk)
                
                try:
                    await client.send_message(
                        subscription.user_id,
                        f"<b>⚠️ Your subscription to {service.service_name} has expired.\n\nUse /buyservice to renew your subscription.</b>"
                    )
                except Exception as e:
                    LOGGER(__name__).error(f"Error sending expiry notification: {str(e)}")
    
    except Exception as e:
        LOGGER(__name__).error(f"Error in remove_from_db: {str(e)}")
