import asyncio
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from pyrogram import Client, filters
from pyrogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, 
    CallbackQuery, Message
)
from motor.motor_asyncio import AsyncIOMotorDatabase
from umongo import Document, fields, Instance, validate

from config import ADMINS, AUTHS, POWERED_BY
from database import (
    get_user, create_user, update_user_last_seen,
    get_services, get_service_by_id, create_service,
    get_user_subscriptions, get_subscription, add_subscription,
    remove_subscription, update_subscription, get_all_users_with_active_subs,
    get_user_by_id, get_expired_subscriptions, cleanup_expired_subscriptions,
    get_subscription_stats, create_payment_record, update_payment_status,
    get_payment_by_razorpay_id, initialize_default_services, check_db_connection
)

# Helper functions for admin checks
async def get_admin_list() -> List[int]:
    return ADMINS

async def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

async def is_auth_user(user_id: int) -> bool:
    return user_id in AUTHS

# Button creation functions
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

# Command Handlers

# Start command with main menu
@Client.on_message(filters.command("start"))
async def start_command(client: Client, message: Message):
    """Handle /start command with main menu"""
    user = message.from_user
    text = f"""👋 **Welcome to {POWERED_BY} Subscription Bot!**

🎯 **What can I do?**
• 💎 Purchase premium service subscriptions
• 📋 View your active subscriptions  
• 🔗 Generate invite links
• 📞 Get support anytime

💡 **Quick Start:**
Use /menu to access all features or click the buttons below!

<blockquote>🔹 Powered by {POWERED_BY}</blockquote>"""
    
    await message.reply_text(
        text,
        reply_markup=create_main_menu_keyboard(user.id)
    )

# Menu command with main actions
@Client.on_message(filters.command("menu"))
async def menu_command(client: Client, message: Message):
    """Handle /menu command with main menu"""
    user = message.from_user
    text = """🎯 **Main Menu**

Choose an option below to get started:"""
    
    await message.reply_text(
        text,
        reply_markup=create_main_menu_keyboard(user.id)
    )

# Help command with comprehensive help
@Client.on_message(filters.command("help"))
async def help_command(client: Client, message: Message):
    """Handle /help command with inline help menu"""
    user = message.from_user
    text = """❓ **Help & Support**

**📋 Available Commands:**
• `/menu` - Main menu with all options
• `/plans` - View available subscription plans  
• `/mysub` - Check your subscriptions
• `/settings` - User preferences

**💎 Getting Started:**
1. Use /plans to see available services
2. Click "Buy Now" to purchase
3. Complete payment via Razorpay
4. Get your invite link automatically!

**📞 Need Help?**
Click the button below to contact our support team!"""
    
    buttons = [
        [InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin"),
         InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu")],
        [InlineKeyboardButton("💎 View Plans", callback_data="plans"),
         InlineKeyboardButton("📋 My Subscriptions", callback_data="mysub")]
    ]
    
    await message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

# Settings command
@Client.on_message(filters.command("settings"))
async def settings_command(client: Client, message: Message):
    """Handle /settings command with user preferences"""
    user = message.from_user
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
    
    await message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons)
    )

# Plans command enhanced
@Client.on_message(filters.command("plans"))
async def plans_command(client: Client, message: Message):
    """Enhanced /plans command with inline keyboard"""
    user = message.from_user
    
    try:
        services = await get_services()
        
        if not services:
            text = """💎 **No Plans Available** 😔

        We currently don't have any active subscription plans. Please check back later!"""
            buttons = [
                [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_menu"),
                 InlineKeyboardButton("📞 Contact Support", callback_data="contact_admin")]
            ]
        else:
            text = "💎 **Available Subscription Plans**\n\n"

            for service in services:
                text += f"""📦 **{service['name']}**
        💰 **Price:** ₹{service['price']}
        ⏰ **Duration:** {service['duration_days']} days
        📝 **Description:** {service.get('description', 'Premium service access')}

        """

            text += "<blockquote>💡 Click 'Buy Now' to get started!</blockquote>"
            buttons = [
                [InlineKeyboardButton("💳 Buy Now ⚡️", callback_data="buy_now")],
                [InlineKeyboardButton("🔙 Back 🔙", callback_data="back_menu"),
                 InlineKeyboardButton("📞 Contact Support 📞", callback_data="contact_admin")]
            ]
        
        await message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await message.reply_text(
            f"❌ **Error loading plans:** {str(e)}\n\nPlease try again later.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_menu")]])
        )

# MySub command enhanced
@Client.on_message(filters.command("mysub"))
async def mysub_command(client: Client, message: Message):
    """Enhanced /mysub command with inline keyboard"""
    user = message.from_user
    user_id = user.id
    
    try:
        subscriptions = await get_user_subscriptions(user_id)
        
        if not subscriptions:
            text = """📋 **No Active Subscriptions** 📭

You don't have any active subscriptions yet.
Get started by purchasing a plan!"""
            await message.reply_text(
                text,
                reply_markup=create_no_sub_keyboard(user_id),
                parse_mode="Markdown"
            )
            return
        
        text = "📋 **Your Active Subscriptions**\n\n"
        
        for i, sub in enumerate(subscriptions, 1):
            service = await get_service_by_id(sub['service_id'])
            if service:
                days_left = (sub['end_date'] - datetime.now()).days
                text += f"""📦 **Subscription #{i}**
🏷️ **Service:** {service['name']}
💰 **Price:** ₹{service['price']}
⏰ **Expires:** {sub['end_date'].strftime('%d/%m/%Y')}
📅 **Days Left:** {days_left}
"""
                if days_left <= 3:
                    text += "⚠️ **Expires Soon!**\n"
                text += "\n"
        
        text += "<blockquote>💡 Use the buttons below to manage your subscriptions</blockquote>"
        
        await message.reply_text(
            text,
            reply_markup=create_mysub_keyboard(user_id, subscriptions[0].service_id),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await message.reply_text(
            f"❌ **Error loading subscriptions:** {str(e)}\n\nPlease try again later.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_menu")]])
        )

# User Info command (Admin)
@Client.on_message(filters.command("user_info") & filters.user(ADMINS))
async def user_info_command(client: Client, message: Message):
    """Enhanced /user_info admin command with inline keyboard"""
    if len(message.text.split()) < 2:
        await message.reply_text(
            "❌ **Usage:** /user_info [user_id]\n\n👥 Provide a user ID to check their information.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
        return
    
    try:
        target_user_id = int(message.text.split()[1])
        target_user = await get_user_by_id(target_user_id)
        
        if not target_user:
            await message.reply_text(
                "❌ **User Not Found**\n\nThe specified user ID doesn't exist in our database.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        subscriptions = await get_user_subscriptions(target_user_id)
        
        text = f"""👤 **User Information**

🆔 **User ID:** `{target_user_id}`
👤 **Username:** @{target_user.username or 'N/A'}
📝 **First Name:** {target_user.first_name or 'N/A'}
📅 **Last Seen:** {target_user.last_seen.strftime('%d/%m/%Y %H:%M')}
🔄 **Status:** {'✅ Active' if target_user.is_active else '❌ Inactive'}

📊 **Subscriptions:** {len(subscriptions)} active"""
        
        if subscriptions:
            for i, sub in enumerate(subscriptions, 1):
                service = await get_service_by_id(sub.service_id)
                if service:
                    days_left = (sub.end_date - datetime.now()).days
                    text += f"""
📦 **Subscription #{i}:**
• **Service:** {service.name}
• **Price:** ₹{service.price}
• **Expires:** {sub.end_date.strftime('%d/%m/%Y')}
• **Days Left:** {days_left}"""
        
        buttons = [
            [InlineKeyboardButton("🔄 Renew Subscription", callback_data=f"renew_admin_{target_user_id}"),
             InlineKeyboardButton("🗑️ Remove Subscription", callback_data=f"remove_admin_{target_user_id}")],
            [InlineKeyboardButton("✉️ Send Message", callback_data=f"message_user_{target_user_id}"),
             InlineKeyboardButton("👤 View Profile", callback_data=f"view_profile_{target_user_id}")],
            [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
        ]
        
        await message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except ValueError:
        await message.reply_text(
            "❌ **Invalid User ID**\n\nPlease provide a valid numeric user ID.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
    except Exception as e:
        await message.reply_text(
            f"❌ **Error:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )

# AddSub command enhanced (Admin)
@Client.on_message(filters.command("addsub") & filters.user(ADMINS))
async def addsub_command(client: Client, message: Message):
    """Enhanced /addsub admin command with inline keyboard"""
    if len(message.text.split()) < 3:
        await message.reply_text(
            """❌ **Usage:** /addsub [user_id] [service_id] [duration_days]

**Example:** `/addsub 123456789 1 30`""",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
        return
    
    try:
        parts = message.text.split()
        user_id = int(parts[1])
        service_id = int(parts[2])
        duration_days = int(parts[3]) if len(parts) > 3 else 30
        
        target_user = await get_user_by_id(user_id)
        if not target_user:
            await message.reply_text(
                "❌ **User Not Found**\n\nThe specified user doesn't exist.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        service = await get_service_by_id(service_id)
        if not service:
            await message.reply_text(
                "❌ **Service Not Found**\n\nThe specified service doesn't exist.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        text = f"""➕ **Add Subscription Confirmation**

👤 **User:** {target_user.first_name} (`{user_id}`)
💎 **Service:** {service.name}
⏰ **Duration:** {duration_days} days
💰 **Price:** ₹{service.price}

Do you want to proceed with adding this subscription?"""
        
        buttons = [
            [InlineKeyboardButton("✅ Confirm Add", callback_data=f"confirm_addsub_{service_id}_{user_id}_{duration_days}"),
             InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
        ]
        
        await message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except ValueError:
        await message.reply_text(
            "❌ **Invalid Parameters**\n\nPlease provide valid numeric values.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
    except Exception as e:
        await message.reply_text(
            f"❌ **Error:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )

# RemoveSub command enhanced (Admin)
@Client.on_message(filters.command("remsub") & filters.user(ADMINS))
async def remsub_command(client: Client, message: Message):
    """Enhanced /remsub admin command with inline keyboard"""
    if len(message.text.split()) < 3:
        await message.reply_text(
            """❌ **Usage:** /remsub [user_id] [service_id]

**Example:** `/remsub 123456789 1`""",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
        return
    
    try:
        parts = message.text.split()
        user_id = int(parts[1])
        service_id = int(parts[2])
        
        target_user = await get_user_by_id(user_id)
        if not target_user:
            await message.reply_text(
                "❌ **User Not Found**\n\nThe specified user doesn't exist.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        service = await get_service_by_id(service_id)
        if not service:
            await message.reply_text(
                "❌ **Service Not Found**\n\nThe specified service doesn't exist.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        # Check if subscription exists
        subscription = await subscription_model.find_one({
            "user_id": user_id,
            "service_id": service_id,
            "is_active": True
        })
        
        if not subscription:
            await message.reply_text(
                "❌ **Subscription Not Found**\n\nThis user doesn't have an active subscription for this service.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
            )
            return
        
        text = f"""🗑️ **Remove Subscription Confirmation**

⚠️ **This action will permanently remove the subscription!**

👤 **User:** {target_user.first_name} (`{user_id}`)
💎 **Service:** {service.name}
📅 **Expires:** {subscription.end_date.strftime('%d/%m/%Y')}

Are you sure you want to proceed?"""
        
        buttons = [
            [InlineKeyboardButton("✅ Confirm Remove", callback_data=f"confirm_remove_sub_{service_id}_{user_id}"),
             InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
        ]
        
        await message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except ValueError:
        await message.reply_text(
            "❌ **Invalid Parameters**\n\nPlease provide valid numeric values.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )
    except Exception as e:
        await message.reply_text(
            f"❌ **Error:** {str(e)}",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )

# List Subs command enhanced (Admin)
@Client.on_message(filters.command("list_subs") & filters.user(ADMINS))
async def list_subs_command(client: Client, message: Message):
    """Enhanced /list_subs admin command with inline keyboard"""
    try:
        users = await get_all_users_with_subs()
        
        if not users:
            text = """📊 **No Active Subscriptions**

There are currently no users with active subscriptions."""
            buttons = [
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ]
        else:
            text = f"📊 **Active Subscriptions ({len(users)} users)**\n\n"
            
            for i, user in enumerate(users[:5], 1):  # Limit to first 5 for readability
                subs_count = len([s for s in user.get('subscriptions', []) if s.get('is_active')])
                text += f"👤 **User {i}:** {user.get('first_name', 'Unknown')} (`{user['user_id']}`)\n"
                text += f"📊 **Active Subs:** {subs_count}\n\n"
            
            if len(users) > 5:
                text += f"... and {len(users) - 5} more users\n\n"
            
            buttons = [
                [InlineKeyboardButton("🔄 Refresh", callback_data="refresh_users"),
                 InlineKeyboardButton("📊 Full List", callback_data="full_user_list")],
                [InlineKeyboardButton("✉️ Broadcast All", callback_data="broadcast_all"),
                 InlineKeyboardButton("🗑️ Remove All", callback_data="remove_all_subs")],
                [InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_panel")]
            ]
        
        await message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await message.reply_text(
            f"❌ **Error loading subscriptions:** {str(e)}\n\nPlease try again later.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]])
        )

# Broadcast command enhanced (Admin)
@Client.on_message(filters.command("broadcast") & filters.user(ADMINS))
async def broadcast_command(client: Client, message: Message):
    """Enhanced /broadcast admin command with inline keyboard"""
    if len(message.text.split()) < 2:
        text = """📢 **Broadcast System**

Send a message to all active users!

**Usage:** `/broadcast [your message]`

**Example:** 
`/broadcast Hello everyone! New features are available.`

⚠️ **Note:** This will send to all users with active subscriptions."""
        
        buttons = [
            [InlineKeyboardButton("📊 View Status", callback_data="broadcast_status"),
             InlineKeyboardButton("⏸️ Pause All", callback_data="pause_all")],
            [InlineKeyboardButton("❌ Cancel Broadcast", callback_data="cancel_broadcast"),
             InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]
        ]
    else:
        broadcast_text = message.text.split(" ", 1)[1]
        
        text = f"""📢 **Broadcast Confirmation**

**Message to send:**
{broadcast_text}

**Recipients:** All users with active subscriptions

Do you want to proceed with this broadcast?"""
        
        buttons = [
            [InlineKeyboardButton("✅ Confirm Broadcast", callback_data="confirm_broadcast"),
             InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")],
            [InlineKeyboardButton("⏸️ Pause After Send", callback_data="pause_after_broadcast")]
        ]
    
    await message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown"
    )

# Admin panel command
@Client.on_message(filters.command("admin") & filters.user(ADMINS))
async def admin_command(client: Client, message: Message):
    """Admin panel with inline keyboard"""
    text = """👑 **Admin Panel**

Welcome to the administration panel! Choose an option below:"""
    
    await message.reply_text(
        text,
        reply_markup=create_admin_keyboard()
    )