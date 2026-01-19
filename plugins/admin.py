from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from database.database import (
    add_service,
    get_all_users,
    get_total_users_count,
    get_total_services_count,
    get_total_subscriptions_count,
    add_subscription,
    get_user_subscriptions,
    delete_subscription,
    get_service
)
from config import ADMINS, POWERED_BY
import time


user_states = {}


@Client.on_message(filters.command("addservice") & filters.private & filters.user(ADMINS))
async def add_service_command(client: Client, message: Message):
    user_id = message.from_user.id
    user_states[user_id] = {"state": "waiting_service_name"}
    
    await message.reply_text(
        "<b>📝 Add New Service\n\nPlease provide the service name:</b>"
    )


@Client.on_message(filters.command("broadcast") & filters.private & filters.user(ADMINS))
async def broadcast_command(client: Client, message: Message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text(
            "<b>❌ Usage: /broadcast <message>\n\nOr reply to a message with /broadcast</b>"
        )
        return
    
    users = await get_all_users()
    
    if message.reply_to_message:
        broadcast_message = message.reply_to_message
    else:
        broadcast_text = message.text.split(None, 1)[1]
        broadcast_message = None
    
    success = 0
    failed = 0
    
    status_message = await message.reply_text(
        f"<b>📢 Broadcasting message...\n\n✅ Sent: {success}\n❌ Failed: {failed}\n⏳ Remaining: {len(users)}</b>"
    )
    
    for user_id in users:
        try:
            if broadcast_message:
                await broadcast_message.copy(user_id)
            else:
                await client.send_message(user_id, broadcast_text)
            success += 1
        except Exception as e:
            failed += 1
            print(f"Failed to send to {user_id}: {str(e)}")
        
        if (success + failed) % 10 == 0:
            try:
                await status_message.edit_text(
                    f"<b>📢 Broadcasting message...\n\n✅ Sent: {success}\n❌ Failed: {failed}\n⏳ Remaining: {len(users) - success - failed}</b>"
                )
            except:
                pass
    
    await status_message.edit_text(
        f"<b>✅ Broadcast Complete!\n\n📊 Total Users: {len(users)}\n✅ Successful: {success}\n❌ Failed: {failed}</b>"
    )


@Client.on_message(filters.command("stats") & filters.private & filters.user(ADMINS))
async def stats_command(client: Client, message: Message):
    total_users = await get_total_users_count()
    total_services = await get_total_services_count()
    total_subscriptions = await get_total_subscriptions_count()
    
    stats_text = f"""<b>📊 Bot Statistics

👥 Total Users: {total_users}
📦 Total Services: {total_services}
📋 Active Subscriptions: {total_subscriptions}

〽️ Powered by {POWERED_BY}</b>"""
    
    await message.reply_text(stats_text)


@Client.on_message(filters.command("addsub") & filters.private & filters.user(ADMINS))
async def add_subscription_command(client: Client, message: Message):
    user_id = message.from_user.id
    user_states[user_id] = {"state": "waiting_user_id_for_sub"}
    
    await message.reply_text(
        "<b>📝 Add Subscription Manually\n\nPlease provide the user ID:</b>"
    )


@Client.on_message(filters.command("delsub") & filters.private & filters.user(ADMINS))
async def delete_subscription_command(client: Client, message: Message):
    user_id = message.from_user.id
    user_states[user_id] = {"state": "waiting_user_id_for_delsub"}
    
    await message.reply_text(
        "<b>🗑 Delete Subscription\n\nPlease provide the user ID:</b>"
    )


@Client.on_message(filters.private & filters.user(ADMINS) & ~filters.command(["start", "help", "buyservice", "mysub", "plans", "addservice", "broadcast", "stats", "addsub", "delsub"]))
async def handle_admin_inputs(client: Client, message: Message):
    user_id = message.from_user.id
    
    if user_id not in user_states:
        return
    
    state_data = user_states[user_id]
    state = state_data.get("state")
    
    if state == "waiting_service_name":
        service_name = message.text.strip()
        user_states[user_id] = {
            "state": "waiting_service_description",
            "service_name": service_name
        }
        await message.reply_text(
            "<b>📝 Please provide a description for the service:</b>"
        )
    
    elif state == "waiting_service_description":
        description = message.text.strip()
        user_states[user_id]["description"] = description
        user_states[user_id]["state"] = "waiting_group_ids"
        await message.reply_text(
            "<b>📝 Now provide the group IDs (space or comma-separated):\n\nExample: -1001234567890 -1009876543210</b>"
        )
    
    elif state == "waiting_group_ids":
        group_ids_text = message.text.strip()
        group_ids = []
        
        for gid in group_ids_text.replace(",", " ").split():
            try:
                group_ids.append(int(gid))
            except:
                pass
        
        if not group_ids:
            await message.reply_text(
                "<b>❌ Invalid group IDs. Please provide valid group IDs.</b>"
            )
            return
        
        user_states[user_id]["group_ids"] = group_ids
        user_states[user_id]["state"] = "waiting_plans"
        await message.reply_text(
            "<b>📝 Now provide the plans in the format: <code>1day:price, 7day:price, 1month:price</code>\n\nExample: 1month:30, 3month:75, 6month:140</b>"
        )
    
    elif state == "waiting_plans":
        plans_text = message.text.strip()
        plans = {}
        
        for plan in plans_text.split(","):
            try:
                duration, price = plan.strip().split(":")
                plans[duration.strip()] = {"price": int(price.strip())}
            except:
                pass
        
        if not plans:
            await message.reply_text(
                "<b>❌ Invalid plans format. Please provide plans in the correct format.</b>"
            )
            return
        
        service_name = state_data["service_name"]
        description = state_data["description"]
        group_ids = state_data["group_ids"]
        
        service_id = await add_service(
            service_name=service_name,
            description=description,
            group_ids=group_ids,
            plans=plans
        )
        
        del user_states[user_id]
        
        await message.reply_text(
            f"<b>✅ Service '{service_name}' with plans and description has been successfully added!</b>"
        )
    
    elif state == "waiting_user_id_for_sub":
        try:
            target_user_id = int(message.text.strip())
            user_states[user_id]["target_user_id"] = target_user_id
            user_states[user_id]["state"] = "waiting_service_id_for_sub"
            
            await message.reply_text(
                "<b>📝 Please provide the service ID:</b>"
            )
        except:
            await message.reply_text(
                "<b>❌ Invalid user ID. Please provide a valid user ID.</b>"
            )
    
    elif state == "waiting_service_id_for_sub":
        service_id = message.text.strip()
        service = await get_service(service_id)
        
        if not service:
            await message.reply_text(
                "<b>❌ Service not found. Please provide a valid service ID.</b>"
            )
            return
        
        user_states[user_id]["service_id"] = service_id
        user_states[user_id]["state"] = "waiting_duration_for_sub"
        
        plan_text = "\n".join([f"• {k}" for k in service.plans.keys()])
        
        await message.reply_text(
            f"<b>📝 Please provide the plan duration:\n\n{plan_text}\n\nExample: 1month</b>"
        )
    
    elif state == "waiting_duration_for_sub":
        duration = message.text.strip()
        service_id = state_data["service_id"]
        target_user_id = state_data["target_user_id"]
        
        service = await get_service(service_id)
        
        if duration not in service.plans:
            await message.reply_text(
                "<b>❌ Invalid duration. Please provide a valid plan duration.</b>"
            )
            return
        
        duration_map = {
            "1day": 86400,
            "7day": 604800,
            "1week": 604800,
            "1month": 2592000,
            "3month": 7776000,
            "6month": 15552000,
            "1year": 31536000,
            "1hour": 3600,
            "24hour": 86400,
            "30min": 1800,
            "60min": 3600
        }
        
        duration_seconds = duration_map.get(duration, 0)
        expiry_time = time.time() + duration_seconds
        
        await add_subscription(
            user_id=target_user_id,
            service_id=service_id,
            pay_id="MANUAL_ADMIN",
            expiry=expiry_time
        )
        
        del user_states[user_id]
        
        await message.reply_text(
            f"<b>✅ Subscription added successfully for user {target_user_id}!</b>"
        )
    
    elif state == "waiting_user_id_for_delsub":
        try:
            target_user_id = int(message.text.strip())
            subscriptions = await get_user_subscriptions(target_user_id)
            
            if not subscriptions:
                await message.reply_text(
                    f"<b>❌ No subscriptions found for user {target_user_id}.</b>"
                )
                del user_states[user_id]
                return
            
            deleted = 0
            for sub in subscriptions:
                await delete_subscription(sub.pk)
                deleted += 1
            
            await message.reply_text(
                f"<b>✅ Deleted {deleted} subscription(s) for user {target_user_id}!</b>"
            )
            
            del user_states[user_id]
        except:
            await message.reply_text(
                "<b>❌ Invalid user ID. Please provide a valid user ID.</b>"
            )
