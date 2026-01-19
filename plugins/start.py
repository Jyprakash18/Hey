from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from database.database import add_user, Users
from config import ADMINS, USER_REPLY_TEXT, IMG_URL, POWERED_BY


@Client.on_message(filters.command("start") & filters.private)
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id
    
    await add_user(user_id)
    
    user = await Users.find_one({"_id": user_id})
    
    welcome_text = f"""<b>👋 Welcome {message.from_user.first_name}!

🤖 I'm a Subscription Management Bot

I can help you:
• Browse available subscription services
• Purchase subscriptions with secure payments
• Manage your active subscriptions
• Get instant access to premium groups

Use the buttons below to get started!</b>

<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"""
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📦 Browse Services", callback_data="browse_services"),
            InlineKeyboardButton("📋 My Subscriptions", callback_data="my_subscriptions")
        ],
        [
            InlineKeyboardButton("💰 View Plans", callback_data="view_plans"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help_menu")
        ]
    ])
    
    try:
        await message.reply_photo(
            photo=IMG_URL,
            caption=welcome_text,
            reply_markup=keyboard
        )
    except:
        await message.reply_text(
            text=welcome_text,
            reply_markup=keyboard,
            disable_web_page_preview=True
        )


@Client.on_message(filters.command("help") & filters.private)
async def help_command(client: Client, message: Message):
    help_text = f"""<b>📚 Help & Commands

👤 User Commands:
/start - Start the bot
/buyservice - Browse and purchase services
/mysub - Check your active subscriptions
/plans - View all available plans

👨‍💼 Admin Commands:
/addservice - Add a new service
/broadcast - Send message to all users
/stats - View bot statistics
/addsub - Manually add subscription
/delsub - Remove user's subscription

💳 Payment Process:
1. Choose a service from /buyservice
2. Select your preferred plan
3. Complete payment via Razorpay (UPI/Card/Wallet)
4. Get instant access to the group

📞 Support: Contact {POWERED_BY}</b>"""
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")]
    ])
    
    await message.reply_text(
        text=help_text,
        reply_markup=keyboard,
        disable_web_page_preview=True
    )


@Client.on_callback_query(filters.regex("^back_to_start$"))
async def back_to_start_callback(client: Client, callback_query):
    user_id = callback_query.from_user.id
    
    welcome_text = f"""<b>👋 Welcome {callback_query.from_user.first_name}!

🤖 I'm a Subscription Management Bot

I can help you:
• Browse available subscription services
• Purchase subscriptions with secure payments
• Manage your active subscriptions
• Get instant access to premium groups

Use the buttons below to get started!</b>

<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"""
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📦 Browse Services", callback_data="browse_services"),
            InlineKeyboardButton("📋 My Subscriptions", callback_data="my_subscriptions")
        ],
        [
            InlineKeyboardButton("💰 View Plans", callback_data="view_plans"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help_menu")
        ]
    ])
    
    await callback_query.message.edit_text(
        text=welcome_text,
        reply_markup=keyboard,
        disable_web_page_preview=True
    )


@Client.on_callback_query(filters.regex("^help_menu$"))
async def help_menu_callback(client: Client, callback_query):
    help_text = f"""<b>📚 Help & Commands

👤 User Commands:
/start - Start the bot
/buyservice - Browse and purchase services
/mysub - Check your active subscriptions
/plans - View all available plans

👨‍💼 Admin Commands:
/addservice - Add a new service
/broadcast - Send message to all users
/stats - View bot statistics
/addsub - Manually add subscription
/delsub - Remove user's subscription

💳 Payment Process:
1. Choose a service from /buyservice
2. Select your preferred plan
3. Complete payment via Razorpay (UPI/Card/Wallet)
4. Get instant access to the group

📞 Support: Contact {POWERED_BY}</b>"""
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")]
    ])
    
    await callback_query.message.edit_text(
        text=help_text,
        reply_markup=keyboard,
        disable_web_page_preview=True
    )
