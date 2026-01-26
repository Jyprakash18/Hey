import asyncio
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from pyrogram import Client, filters
from pyrogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, 
    CallbackQuery, Message
)

from config import ADMINS, AUTHS, POWERED_BY, BASE_URL
from database import (
    get_user, create_user, update_user_last_seen,
    get_services, get_service_by_id, create_service,
    get_user_subscriptions, get_subscription, add_subscription,
    remove_subscription, update_subscription, get_all_users_with_active_subs,
    get_user_by_id, get_expired_subscriptions, cleanup_expired_subscriptions,
    get_subscription_stats, create_payment_record, update_payment_status,
    get_payment_by_razorpay_id, initialize_default_services, check_db_connection
)

# Helper functions for button creation (moved from handlers)
def create_main_menu_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Create main menu with inline keyboard"""
    buttons = [
        [InlineKeyboardButton("📋 My Subscriptions", callback_data="mysub"),
         InlineKeyboardButton("💎 View Plans", callback_data="plans")],
        [InlineKeyboardButton("🔗 Generate Link", callback_data="gen_link"),
         InlineKeyboardButton("❓ Help", callback_data="help")],
        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
    ]
    
    # Add admin buttons if user is admin
    if user_id in ADMINS:
        buttons.extend([
            [InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")],
        ])
    
    return InlineKeyboardMarkup(buttons)

def create_plans_keyboard() -> InlineKeyboardMarkup:
    """Create plans display with inline keyboard"""
    buttons = [
        [InlineKeyboardButton("💳 Buy Now ⚡️", callback_data="buy_now")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu"),
         InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_mysub_keyboard(user_id: int, service_id: int) -> InlineKeyboardMarkup:
    """Create my subscriptions inline keyboard"""
    buttons = [
        [InlineKeyboardButton("🔄 Renew", callback_data=f"renew_sub_{service_id}_{user_id}"),
         InlineKeyboardButton("💳 Buy Plans", callback_data="buy_now")],
        [InlineKeyboardButton("❓ Help", callback_data="help"),
         InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_no_sub_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Create keyboard for users with no subscriptions"""
    buttons = [
        [InlineKeyboardButton("🔗 Generate Invite Link 🔗", callback_data="generate_link")],
        [InlineKeyboardButton("💎 View Plans", callback_data="plans"),
         InlineKeyboardButton("❓ Help", callback_data="help")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_admin_keyboard() -> InlineKeyboardMarkup:
    """Create admin panel inline keyboard"""
    buttons = [
        [InlineKeyboardButton("👥 List Users", callback_data="list_users"),
         InlineKeyboardButton("💎 Add Service", callback_data="add_service")],
        [InlineKeyboardButton("📊 Broadcast", callback_data="broadcast"),
         InlineKeyboardButton("📈 Stats", callback_data="stats")],
        [InlineKeyboardButton("🗑️ Remove Sub", callback_data="remsub"),
         InlineKeyboardButton("➕ Add Sub", callback_data="addsub")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_confirm_keyboard(action: str, service_id: int, user_id: int) -> InlineKeyboardMarkup:
    """Create confirmation dialog keyboard"""
    buttons = [
        [InlineKeyboardButton("✅ Confirm", callback_data=f"confirm_{action}_{service_id}_{user_id}"),
         InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_broadcast_keyboard() -> InlineKeyboardMarkup:
    """Create broadcast control keyboard"""
    buttons = [
        [InlineKeyboardButton("⏸️ Pause", callback_data="pause_broadcast"),
         InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast")],
        [InlineKeyboardButton("🔄 Resume", callback_data="resume_broadcast"),
         InlineKeyboardButton("📊 Status", callback_data="broadcast_status")]
    ]
    return InlineKeyboardMarkup(buttons)

def create_duration_keyboard(service_id: int, user_id: int) -> InlineKeyboardMarkup:
    """Create duration selection keyboard"""
    buttons = [
        [InlineKeyboardButton("1 Month", callback_data=f"add_duration_30_{service_id}_{user_id}"),
         InlineKeyboardButton("3 Months", callback_data=f"add_duration_90_{service_id}_{user_id}")],
        [InlineKeyboardButton("6 Months", callback_data=f"add_duration_180_{service_id}_{user_id}"),
         InlineKeyboardButton("1 Year", callback_data=f"add_duration_365_{service_id}_{user_id}")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
    ]
    return InlineKeyboardMarkup(buttons)

# Global variables for broadcast management
broadcast_messages = {}
broadcast_paused = {}
broadcast_cancelled = {}

# Callback Query Handlers

@Client.on_callback_query(filters.regex(r"^buy_now"))
async def buy_now_callback(client: Client, callback_query: CallbackQuery):
    """Handle buy now button click"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("🔄 Redirecting to buy service...")
    
    # Get available services
    services = await get_services()
    
    if not services:
        await callback_query.edit_message_text(
            "❌ **No services available**\n\nPlease contact support for assistance.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")],
                [InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
            ])
        )
        return
    
    text = """💳 **Purchase Service**

Select a service to purchase:

**Available Services:**"""
    
    buttons = []
    for i, service in enumerate(services[:3], 1):  # Show up to 3 services
        text += f"\n{i}. **{service['name']}** - ₹{service['price']}/{service['duration_days']} days"
        buttons.append([InlineKeyboardButton(
            f"💎 {service['name']} ₹{service['price']}", 
            callback_data=f"buy_service_{service['service_id']}"
        )])
    
    buttons.extend([
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
    ])
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

@Client.on_callback_query(filters.regex(r"^buy_service_(\d+)"))
async def buy_service_callback(client: Client, callback_query: CallbackQuery):
    """Handle specific service purchase"""
    user_id = callback_query.from_user.id
    service_id = int(callback_query.data.split("_")[2])
    
    await callback_query.answer("🔄 Processing purchase...")
    
    # Create Razorpay payment link (placeholder implementation)
    service = await get_service_by_id(service_id)
    if not service:
        await callback_query.edit_message_text(
            "❌ **Service not found!**",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_menu")]])
        )
        return
    
    # Here you would create a Razorpay payment link
    payment_url = f"{BASE_URL}payment?service_id={service_id}&user_id={user_id}"
    
    text = f"""💳 **Payment Link Generated**

💎 **Service:** {service.name}
💰 **Amount:** ₹{service.price}
⏰ **Duration:** {service.duration_days} days

🔗 **Payment URL:** [Click here to pay]({payment_url})

⚠️ **Important:**
• Click the link above to complete payment
• Payment will be processed via Razorpay
• You'll receive your invite link automatically after payment

**Having issues?** Contact support below!"""
    
    buttons = [
        [InlineKeyboardButton("🔗 Open Payment Link", url=payment_url)],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_action"),
         InlineKeyboardButton("📞 Support", callback_data="contact_admin")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

@Client.on_callback_query(filters.regex(r"^renew_sub_(\d+)_(\d+)"))
async def renew_subscription_callback(client: Client, callback_query: CallbackQuery):
    """Handle subscription renewal"""
    parts = callback_query.data.split("_")
    service_id = int(parts[2])
    user_id = int(parts[3])
    
    await callback_query.answer("🔄 Processing renewal...")
    
    # Show duration selection
    await callback_query.edit_message_text(
        "🔄 **Renew Subscription**\n\nSelect renewal duration:",
        reply_markup=create_duration_keyboard(service_id, user_id)
    )

@Client.on_callback_query(filters.regex(r"^add_duration_(\d+)_(\d+)_(\d+)"))
async def add_duration_callback(client: Client, callback_query: CallbackQuery):
    """Handle duration selection for renewal"""
    parts = callback_query.data.split("_")
    duration_days = int(parts[2])
    service_id = int(parts[3])
    user_id = int(parts[4])
    
    await callback_query.answer("🔄 Adding subscription...")
    
    try:
        await update_subscription(user_id, service_id, duration_days)
        
        service = await get_service_by_id(service_id)
        
        await callback_query.edit_message_text(
            f"""✅ **Subscription Renewed Successfully!**

🔄 **Action:** Renewal completed
💎 **Service:** {service.name if service else 'Unknown'}
⏰ **Extended by:** {duration_days} days

Your subscription has been extended! 🎉""",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📋 View My Subscriptions", callback_data="mysub")],
                [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
            ])
        )
        
        # Send notification to user (if renewing for another user as admin)
        if user_id != callback_query.from_user.id:
            try:
                await client.send_message(
                    user_id,
                    f"""🔄 **Subscription Renewed**

Your subscription has been renewed by an admin!

💎 **Service:** {service.name if service else 'Unknown'}
⏰ **Extended by:** {duration_days} days

Thank you for using our service! 🎉""",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("📋 My Subscriptions", callback_data="mysub")]
                    ])
                )
            except Exception:
                pass  # User might have blocked the bot
                
    except Exception as e:
        await callback_query.edit_message_text(
            f"❌ **Error renewing subscription:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
            ])
        )

@Client.on_callback_query(filters.regex(r"^remove_sub_(\d+)_(\d+)"))
async def remove_subscription_callback(client: Client, callback_query: CallbackQuery):
    """Handle subscription removal with confirmation"""
    parts = callback_query.data.split("_")
    service_id = int(parts[2])
    user_id = int(parts[3])
    
    service = await get_service_by_id(service_id)
    
    await callback_query.edit_message_text(
        f"""🗑️ **Remove Subscription Confirmation**

⚠️ **This action will permanently remove the subscription!**

👤 **User:** {user_id}
💎 **Service:** {service.name if service else 'Unknown'}

Are you sure you want to proceed?""",
        reply_markup=create_confirm_keyboard("remove_sub", service_id, user_id)
    )

@Client.on_callback_query(filters.regex(r"^confirm_remove_sub_(\d+)_(\d+)"))
async def confirm_remove_subscription_callback(client: Client, callback_query: CallbackQuery):
    """Handle confirmation of subscription removal"""
    parts = callback_query.data.split("_")
    service_id = int(parts[3])
    user_id = int(parts[4])
    
    await callback_query.answer("🗑️ Removing subscription...")
    
    try:
        await remove_subscription(user_id, service_id)
        
        service = await get_service_by_id(service_id)
        
        await callback_query.edit_message_text(
            f"""✅ **Subscription Removed Successfully**

🗑️ **Action:** Subscription removed
👤 **User:** {user_id}
💎 **Service:** {service.name if service else 'Unknown'}

The subscription has been permanently removed.""",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📊 List Users", callback_data="list_users")],
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ])
        )
        
        # Send notification to user
        try:
            await client.send_message(
                user_id,
                f"""🗑️ **Subscription Removed**

Your subscription has been removed by an admin.

💎 **Service:** {service.name if service else 'Unknown'}

If you believe this is an error, please contact support.""",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
                ])
            )
        except Exception:
            pass  # User might have blocked the bot
            
    except Exception as e:
        await callback_query.edit_message_text(
            f"❌ **Error removing subscription:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]
            ])
        )

@Client.on_callback_query(filters.regex(r"^generate_link"))
async def generate_link_callback(client: Client, callback_query: CallbackQuery):
    """Handle invite link generation"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("🔗 Generating invite link...")
    
    try:
        subscriptions = await get_user_subscriptions(user_id)
        
        if not subscriptions:
            await callback_query.edit_message_text(
                """❌ **No Active Subscriptions**

You need an active subscription to generate invite links.

💡 **Get Started:**
• View available plans: /plans
• Purchase a subscription to access premium groups""",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("💎 View Plans", callback_data="plans")],
                    [InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
                ])
            )
            return
        
        # Generate invite links for all active subscriptions
        links_text = "🔗 **Your Invite Links**\n\n"
        buttons = []
        
        for sub in subscriptions:
            service = await get_service_by_id(sub.service_id)
            if service and service.group_link:
                days_left = (sub.end_date - datetime.now()).days
                links_text += f"""💎 **{service.name}**
🔗 **Link:** [Click here]({service.group_link})
⏰ **Expires:** {days_left} days
"""
                buttons.append([InlineKeyboardButton(f"🔗 {service.name}", url=service.group_link)])
        
        if not buttons:
            await callback_query.edit_message_text(
                "❌ **No invite links available**\n\nContact support for assistance.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
                ])
            )
            return
        
        buttons.extend([
            [InlineKeyboardButton("🔄 Refresh Links", callback_data="generate_link")],
            [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
        ])
        
        await callback_query.edit_message_text(
            links_text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await callback_query.edit_message_text(
            f"❌ **Error generating links:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
            ])
        )

@Client.on_callback_query(filters.regex(r"^contact_admin"))
async def contact_admin_callback(client: Client, callback_query: CallbackQuery):
    """Handle contact admin button"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("📞 Opening contact options...")
    
    text = """📞 **Contact Support**

Get in touch with our support team:

👥 **Admin Contacts:**"""
    
    # Add admin contacts from config
    buttons = []
    for admin_id in ADMINS:
        try:
            user = await client.get_users(admin_id)
            buttons.append([InlineKeyboardButton(f"👤 @{user.username}", url=f"tg://user?id={admin_id}")])
        except Exception:
            buttons.append([InlineKeyboardButton(f"👤 Admin {admin_id}", url=f"tg://user?id={admin_id}")])
    
    buttons.extend([
        [InlineKeyboardButton("💬 Start Conversation", url=f"https://t.me/{client.username}")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_menu")]
    ])
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

@Client.on_callback_query(filters.regex(r"^help"))
async def help_callback(client: Client, callback_query: CallbackQuery):
    """Handle help button"""
    user_id = callback_query.from_user.id
    
    text = """❓ **Help & Support**

**🔧 Common Issues:**
• **Payment failed?** → Try again or contact support
• **No invite link?** → Check your active subscriptions
• **Subscription expired?** → Renew via /plans

**📱 Quick Actions:**
• 💎 View plans: /plans
• 📋 Check subscriptions: /mysub  
• 🔗 Generate links: /menu

**💡 Need More Help?**
Click the buttons below for specific assistance:"""
    
    buttons = [
        [InlineKeyboardButton("💳 Payment Help", callback_data="help_payment"),
         InlineKeyboardButton("🔗 Invite Links", callback_data="help_links")],
        [InlineKeyboardButton("💎 Subscription Help", callback_data="help_subscription"),
         InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

@Client.on_callback_query(filters.regex(r"^back_menu"))
async def back_menu_callback(client: Client, callback_query: CallbackQuery):
    """Handle back to menu button"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("🔙 Returning to main menu...")
    
    text = """🎯 **Main Menu**

Choose an option below to get started:"""
    
    await callback_query.edit_message_text(
        text,
        reply_markup=create_main_menu_keyboard(user_id)
    )

@Client.on_callback_query(filters.regex(r"^admin_panel"))
async def admin_panel_callback(client: Client, callback_query: CallbackQuery):
    """Handle admin panel button"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    await callback_query.answer("👑 Opening admin panel...")
    
    text = """👑 **Admin Panel**

Welcome to the administration panel! Choose an option below:"""
    
    await callback_query.edit_message_text(
        text,
        reply_markup=create_admin_keyboard()
    )

@Client.on_callback_query(filters.regex(r"^list_users"))
async def list_users_callback(client: Client, callback_query: CallbackQuery):
    """Handle list users admin button"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    await callback_query.answer("📊 Loading users...")
    
    try:
        users = await get_all_users_with_subs()
        
        if not users:
            text = """📊 **No Active Subscriptions**

There are currently no users with active subscriptions."""
            buttons = [
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ]
        else:
            text = f"📊 **Active Users ({len(users)})**\n\n"
            
            for i, user in enumerate(users[:10], 1):  # Show first 10
                subs_count = len([s for s in user.get('subscriptions', []) if s.get('is_active')])
                username = user.get('username') or 'N/A'
                first_name = user.get('first_name') or 'Unknown'
                text += f"**{i}.** {first_name} (@{username}) - {subs_count} subs\n"
            
            if len(users) > 10:
                text += f"\n... and {len(users) - 10} more users"
            
            buttons = [
                [InlineKeyboardButton("🔄 Refresh", callback_data="list_users"),
                 InlineKeyboardButton("📊 Full List", callback_data="full_user_list")],
                [InlineKeyboardButton("📢 Broadcast", callback_data="broadcast_all")],
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ]
        
        await callback_query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await callback_query.edit_message_text(
            f"❌ **Error loading users:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ])
        )

@Client.on_callback_query(filters.regex(r"^broadcast"))
async def broadcast_callback(client: Client, callback_query: CallbackQuery):
    """Handle broadcast admin button"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    await callback_query.answer("📢 Opening broadcast system...")
    
    text = """📢 **Broadcast System**

**Current Status:**
• 📊 **Total Active Users:** {users_count}
• ⏸️ **Paused:** {paused}
• ❌ **Cancelled:** {cancelled}

Send a message to all active users using `/broadcast [message]` command.

**Available Actions:**"""
    
    # Get current broadcast status
    users_count = len(await get_all_users_with_subs())
    paused = broadcast_paused.get(user_id, False)
    cancelled = broadcast_cancelled.get(user_id, False)
    
    text = text.format(users_count=users_count, paused="Yes" if paused else "No", cancelled="Yes" if cancelled else "No")
    
    buttons = [
        [InlineKeyboardButton("⏸️ Pause", callback_data="pause_broadcast"),
         InlineKeyboardButton("🔄 Resume", callback_data="resume_broadcast")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast"),
         InlineKeyboardButton("📊 Status", callback_data="broadcast_status")],
        [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

@Client.on_callback_query(filters.regex(r"^cancel_broadcast"))
async def cancel_broadcast_callback(client: Client, callback_query: CallbackQuery):
    """Handle broadcast cancellation"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    broadcast_cancelled[user_id] = True
    
    await callback_query.answer("❌ Broadcast cancelled!")
    
    await callback_query.edit_message_text(
        "❌ **Broadcast Cancelled**\n\nThe broadcast has been cancelled. You can start a new broadcast anytime.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
        ])
    )

@Client.on_callback_query(filters.regex(r"^pause_broadcast"))
async def pause_broadcast_callback(client: Client, callback_query: CallbackQuery):
    """Handle broadcast pause"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    broadcast_paused[user_id] = True
    
    await callback_query.answer("⏸️ Broadcast paused!")
    
    await callback_query.edit_message_text(
        "⏸️ **Broadcast Paused**\n\nThe broadcast has been paused. Click resume to continue.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Resume", callback_data="resume_broadcast")],
            [InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast")],
            [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
        ])
    )

@Client.on_callback_query(filters.regex(r"^resume_broadcast"))
async def resume_broadcast_callback(client: Client, callback_query: CallbackQuery):
    """Handle broadcast resume"""
    user_id = callback_query.from_user.id
    
    if not await is_admin(user_id):
        await callback_query.answer("❌ Access denied!", show_alert=True)
        return
    
    broadcast_paused[user_id] = False
    
    await callback_query.answer("🔄 Broadcast resumed!")
    
    await callback_query.edit_message_text(
        "🔄 **Broadcast Resumed**\n\nThe broadcast has been resumed and will continue sending messages.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⏸️ Pause", callback_data="pause_broadcast")],
            [InlineKeyboardButton("❌ Cancel", callback_data="cancel_broadcast")],
            [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
        ])
    )

@Client.on_callback_query(filters.regex(r"^cancel_action"))
async def cancel_action_callback(client: Client, callback_query: CallbackQuery):
    """Handle generic cancel action"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("❌ Action cancelled")
    
    # Return to main menu or appropriate menu based on user type
    if await is_admin(user_id):
        text = "👑 **Admin Panel**"
        reply_markup = create_admin_keyboard()
    else:
        text = "🎯 **Main Menu**"
        reply_markup = create_main_menu_keyboard(user_id)
    
    await callback_query.edit_message_text(
        text,
        reply_markup=reply_markup
    )

@Client.on_callback_query(filters.regex(r"^toggle_notifications"))
async def toggle_notifications_callback(client: Client, callback_query: CallbackQuery):
    """Handle notification toggle"""
    user_id = callback_query.from_user.id
    
    # This would toggle user notification preferences in database
    await callback_query.answer("🔔 Notifications toggled!")
    
    await callback_query.edit_message_text(
        "🔔 **Notifications Updated**\n\nYour notification preferences have been updated successfully.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back to Settings", callback_data="settings")]
        ])
    )

@Client.on_callback_query(filters.regex(r"^toggle_autorenew"))
async def toggle_autorenew_callback(client: Client, callback_query: CallbackQuery):
    """Handle auto-renewal toggle"""
    user_id = callback_query.from_user.id
    
    # This would toggle user auto-renewal preferences in database
    await callback_query.answer("🔄 Auto-renewal toggled!")
    
    await callback_query.edit_message_text(
        "🔄 **Auto-renewal Updated**\n\nYour auto-renewal preferences have been updated successfully.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back to Settings", callback_data="settings")]
        ])
    )

@Client.on_callback_query(filters.regex(r"^settings"))
async def settings_callback(client: Client, callback_query: CallbackQuery):
    """Handle settings button"""
    user_id = callback_query.from_user.id
    
    text = """⚙️ **User Settings**

**Current Preferences:**
• ✅ Notifications: Enabled
• ✅ Auto-renewal: Off
• 🔔 Reminders: 24h before expiry

**Available Options:**"""
    
    buttons = [
        [InlineKeyboardButton("🔔 Toggle Notifications", callback_data="toggle_notifications")],
        [InlineKeyboardButton("🔄 Auto-renewal", callback_data="toggle_autorenew")],
        [InlineKeyboardButton("❌ Disable All", callback_data="disable_all")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

@Client.on_callback_query(filters.regex(r"^plans"))
async def plans_callback(client: Client, callback_query: CallbackQuery):
    """Handle plans button"""
    user_id = callback_query.from_user.id
    
    # Redirect to /plans command handler
    await callback_query.answer("💎 Loading plans...")
    
    # Edit message to show plans
    text = """💎 **Available Subscription Plans**

**Select a plan to get started:**

1. **💳 Premium Access** - ₹99/month
   • Full access to premium content
   • Priority support
   • No ads

2. **👑 VIP Group** - ₹199/month  
   • Exclusive group access
   • VIP support
   • Special features

3. **⭐ Elite Service** - ₹299/month
   • All premium features
   • Elite community access
   • 24/7 dedicated support

💡 **Click any plan above to proceed with payment!**"""
    
    buttons = [
        [InlineKeyboardButton("💳 Premium Access ₹99", callback_data="buy_service_1"),
         InlineKeyboardButton("👑 VIP Group ₹199", callback_data="buy_service_2")],
        [InlineKeyboardButton("⭐ Elite Service ₹299", callback_data="buy_service_3")],
        [InlineKeyboardButton("🔙 Back 🔙", callback_data="back_menu"),
         InlineKeyboardButton("📞 Contact Support 📞", callback_data="contact_admin")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

@Client.on_callback_query(filters.regex(r"^mysub"))
async def mysub_callback(client: Client, callback_query: CallbackQuery):
    """Handle my subscriptions button"""
    user_id = callback_query.from_user.id
    
    await callback_query.answer("📋 Loading your subscriptions...")
    
    # Redirect to mysub command logic
    try:
        subscriptions = await get_user_subscriptions(user_id)
        
        if not subscriptions:
            text = """📋 **No Active Subscriptions** 📭

You don't have any active subscriptions yet.
Get started by purchasing a plan!"""
            await callback_query.edit_message_text(
                text,
                reply_markup=create_no_sub_keyboard(user_id),
                parse_mode="Markdown"
            )
            return
        
        text = "📋 **Your Active Subscriptions**\n\n"
        
        for i, sub in enumerate(subscriptions, 1):
            service = await get_service_by_id(sub.service_id)
            if service:
                days_left = (sub.end_date - datetime.now()).days
                text += f"""📦 **Subscription #{i}**
🏷️ **Service:** {service.name}
💰 **Price:** ₹{service.price}
⏰ **Expires:** {sub.end_date.strftime('%d/%m/%Y')}
📅 **Days Left:** {days_left}
"""
                if days_left <= 3:
                    text += "⚠️ **Expires Soon!**\n"
                text += "\n"
        
        text += "<blockquote>💡 Use the buttons below to manage your subscriptions</blockquote>"
        
        await callback_query.edit_message_text(
            text,
            reply_markup=create_mysub_keyboard(user_id, subscriptions[0].service_id),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await callback_query.edit_message_text(
            f"❌ **Error loading subscriptions:** {str(e)}\n\nPlease try again later.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_menu")]])
        )

# Help specific callbacks
@Client.on_callback_query(filters.regex(r"^help_payment"))
async def help_payment_callback(client: Client, callback_query: CallbackQuery):
    """Handle payment help"""
    text = """💳 **Payment Help**

**Common Payment Issues:**

❌ **Payment Failed**
• Check your internet connection
• Ensure sufficient balance/limit
• Try again after a few minutes
• Contact your bank if issue persists

❌ **Payment Link Expired**
• Generate a new payment link
• Complete payment within 15 minutes

❌ **Payment Successful but No Access**
• Wait 2-3 minutes for processing
• Check spam folder for confirmation
• Contact support with payment ID

**Still need help?** Contact our support team!"""
    
    buttons = [
        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")],
        [InlineKeyboardButton("🔙 Back to Help", callback_data="help")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

@Client.on_callback_query(filters.regex(r"^help_links"))
async def help_links_callback(client: Client, callback_query: CallbackQuery):
    """Handle invite links help"""
    text = """🔗 **Invite Links Help**

**Getting Your Invite Links:**

✅ **Requirements:**
• Active subscription required
• Completed payment process

🔄 **If Links Don't Appear:**
• Wait 2-3 minutes after payment
• Use /mysub to refresh
• Generate new links with /menu

⚠️ **Important Notes:**
• Links expire after subscription end
• Don't share links publicly
• One link per subscription

**Still having issues?** Contact support!"""
    
    buttons = [
        [InlineKeyboardButton("🔗 Generate Links", callback_data="generate_link")],
        [InlineKeyboardButton("📋 Check Subscriptions", callback_data="mysub")],
        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")],
        [InlineKeyboardButton("🔙 Back to Help", callback_data="help")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

@Client.on_callback_query(filters.regex(r"^help_subscription"))
async def help_subscription_callback(client: Client, callback_query: CallbackQuery):
    """Handle subscription help"""
    text = """💎 **Subscription Help**

**Managing Your Subscriptions:**

📋 **View Subscriptions:**
• Use /mysub command
• Click "My Subscriptions" in menu

🔄 **Renew Subscriptions:**
• Use /plans to buy renewal
• Click "Renew" button in my subscriptions

⏰ **Expiry Information:**
• Subscriptions auto-expire
• Get reminders 24h before expiry
• Renew before expiry to maintain access

🔗 **Getting Support:**
• All admin contacts in contact menu
• Include your user ID for faster help

**Need immediate help?** Contact support!"""
    
    buttons = [
        [InlineKeyboardButton("📋 My Subscriptions", callback_data="mysub")],
        [InlineKeyboardButton("💎 View Plans", callback_data="plans")],
        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")],
        [InlineKeyboardButton("🔙 Back to Help", callback_data="help")]
    ]
    
    await callback_query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )