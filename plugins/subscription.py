from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from database.database import (
    get_all_services,
    get_user_subscriptions,
    get_service,
    add_temp_payment
)
from helper_func import get_remaining_time
from config import RAZORPAY_KEY_ID, RAZORPAY_SECRET_KEY, POWERED_BY
import razorpay
import time


razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_SECRET_KEY))


@Client.on_message(filters.command("buyservice") & filters.private)
async def buy_service_command(client: Client, message: Message):
    services = await get_all_services()
    
    if not services:
        await message.reply_text(
            "<b>❌ No services available at the moment.\n\nPlease check back later!</b>"
        )
        return
    
    text = f"<b>📦 Available Services\n\nSelect a service to view plans and purchase:</b>\n\n"
    
    buttons = []
    for service in services:
        buttons.append([
            InlineKeyboardButton(
                f"🎯 {service.service_name}",
                callback_data=f"service_{service.pk}"
            )
        ])
    
    buttons.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await message.reply_text(text=text, reply_markup=keyboard)


@Client.on_callback_query(filters.regex("^browse_services$"))
async def browse_services_callback(client: Client, callback_query):
    services = await get_all_services()
    
    if not services:
        await callback_query.answer("❌ No services available!", show_alert=True)
        return
    
    text = f"<b>📦 Available Services\n\nSelect a service to view plans and purchase:</b>\n\n"
    
    buttons = []
    for service in services:
        buttons.append([
            InlineKeyboardButton(
                f"🎯 {service.service_name}",
                callback_data=f"service_{service.pk}"
            )
        ])
    
    buttons.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await callback_query.message.edit_text(text=text, reply_markup=keyboard)


@Client.on_callback_query(filters.regex("^service_"))
async def service_details_callback(client: Client, callback_query):
    service_id = callback_query.data.split("_")[1]
    
    service = await get_service(service_id)
    
    if not service:
        await callback_query.answer("❌ Service not found!", show_alert=True)
        return
    
    text = f"""<b>🎯 {service.service_name}

📝 Description:
{service.description}

💰 Available Plans:</b>

"""
    
    plan_names = {
        "1day": "1 Day",
        "7day": "7 Days",
        "1week": "1 Week",
        "1month": "1 Month",
        "3month": "3 Months",
        "6month": "6 Months",
        "1year": "1 Year",
        "1hour": "1 Hour",
        "24hour": "24 Hours",
        "30min": "30 Minutes",
        "60min": "60 Minutes"
    }
    
    buttons = []
    for plan, details in service.plans.items():
        plan_display = plan_names.get(plan, plan)
        price = details.get("price", 0)
        text += f"• {plan_display} - ₹{price}\n"
        buttons.append([
            InlineKeyboardButton(
                f"💳 Buy {plan_display} - ₹{price}",
                callback_data=f"buy_{service.pk}_{plan}"
            )
        ])
    
    text += f"\n<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"
    
    buttons.append([InlineKeyboardButton("🔙 Back to Services", callback_data="browse_services")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await callback_query.message.edit_text(text=text, reply_markup=keyboard)


@Client.on_callback_query(filters.regex("^buy_"))
async def buy_plan_callback(client: Client, callback_query):
    parts = callback_query.data.split("_")
    service_id = parts[1]
    plan_duration = parts[2]
    
    user_id = callback_query.from_user.id
    
    service = await get_service(service_id)
    
    if not service:
        await callback_query.answer("❌ Service not found!", show_alert=True)
        return
    
    if plan_duration not in service.plans:
        await callback_query.answer("❌ Plan not found!", show_alert=True)
        return
    
    price = service.plans[plan_duration].get("price", 0)
    
    plan_names = {
        "1day": "1 Day",
        "7day": "7 Days",
        "1week": "1 Week",
        "1month": "1 Month",
        "3month": "3 Months",
        "6month": "6 Months",
        "1year": "1 Year",
        "1hour": "1 Hour",
        "24hour": "24 Hours",
        "30min": "30 Minutes",
        "60min": "60 Minutes"
    }
    
    plan_display = plan_names.get(plan_duration, plan_duration)
    
    try:
        payment_link = razorpay_client.payment_link.create({
            "amount": price * 100,
            "currency": "INR",
            "description": f"{service.service_name} - {plan_display}",
            "customer": {
                "name": callback_query.from_user.first_name,
                "contact": "+919999999999",
                "email": "customer@example.com"
            },
            "notify": {
                "sms": False,
                "email": False
            },
            "reminder_enable": False,
            "callback_url": "https://t.me/" + client.username,
            "callback_method": "get"
        })
        
        payment_link_id = payment_link["id"]
        payment_url = payment_link["short_url"]
        
        await add_temp_payment(
            user_id=user_id,
            service_id=service_id,
            plan_duration=plan_duration,
            order_id=payment_link_id
        )
        
        text = f"""<b>💳 Payment Details

🎯 Service: {service.service_name}
📅 Plan: {plan_display}
💰 Amount: ₹{price}

Click the button below to complete your payment.

Supported Payment Methods:
• UPI (Google Pay, PhonePe, Paytm, etc.)
• Credit/Debit Cards
• Net Banking
• Wallets

After successful payment, return to the bot to get your invite link!</b>

<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("💳 Pay Now", url=payment_url)],
            [InlineKeyboardButton("🔙 Back to Service", callback_data=f"service_{service_id}")]
        ])
        
        await callback_query.message.edit_text(text=text, reply_markup=keyboard)
        
    except Exception as e:
        await callback_query.answer(f"❌ Error creating payment link: {str(e)}", show_alert=True)


@Client.on_message(filters.command("mysub") & filters.private)
async def my_subscription_command(client: Client, message: Message):
    user_id = message.from_user.id
    
    subscriptions = await get_user_subscriptions(user_id)
    
    if not subscriptions:
        text = "<b>❌ You don't have any active subscriptions.\n\nUse /buyservice to purchase a subscription!</b>"
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Browse Services", callback_data="browse_services")]
        ])
        await message.reply_text(text=text, reply_markup=keyboard)
        return
    
    text = "<b>📋 Your Active Subscriptions:\n\n</b>"
    
    buttons = []
    current_time = time.time()
    
    for sub in subscriptions:
        if sub.expiry > current_time:
            service = await get_service(sub.service_id)
            if service:
                remaining = await get_remaining_time(sub.expiry)
                text += f"<b>🎯 {service.service_name}</b>\n"
                text += f"⏰ Expires in: {remaining}\n"
                text += f"💳 Payment ID: <code>{sub.pay_id}</code>\n\n"
                
                for group_id in service.group_ids:
                    try:
                        invite_link = await client.export_chat_invite_link(group_id)
                        buttons.append([
                            InlineKeyboardButton(
                                f"🔗 Join {service.service_name}",
                                url=invite_link
                            )
                        ])
                    except Exception as e:
                        print(f"Error generating invite link: {str(e)}")
    
    text += f"<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"
    
    buttons.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await message.reply_text(text=text, reply_markup=keyboard)


@Client.on_callback_query(filters.regex("^my_subscriptions$"))
async def my_subscriptions_callback(client: Client, callback_query):
    user_id = callback_query.from_user.id
    
    subscriptions = await get_user_subscriptions(user_id)
    
    if not subscriptions:
        text = "<b>❌ You don't have any active subscriptions.\n\nUse /buyservice to purchase a subscription!</b>"
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Browse Services", callback_data="browse_services")]
        ])
        await callback_query.message.edit_text(text=text, reply_markup=keyboard)
        return
    
    text = "<b>📋 Your Active Subscriptions:\n\n</b>"
    
    buttons = []
    current_time = time.time()
    
    for sub in subscriptions:
        if sub.expiry > current_time:
            service = await get_service(sub.service_id)
            if service:
                remaining = await get_remaining_time(sub.expiry)
                text += f"<b>🎯 {service.service_name}</b>\n"
                text += f"⏰ Expires in: {remaining}\n"
                text += f"💳 Payment ID: <code>{sub.pay_id}</code>\n\n"
                
                for group_id in service.group_ids:
                    try:
                        invite_link = await client.export_chat_invite_link(group_id)
                        buttons.append([
                            InlineKeyboardButton(
                                f"🔗 Join {service.service_name}",
                                url=invite_link
                            )
                        ])
                    except Exception as e:
                        print(f"Error generating invite link: {str(e)}")
    
    text += f"<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"
    
    buttons.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")])
    
    keyboard = InlineKeyboardMarkup(buttons)
    
    await callback_query.message.edit_text(text=text, reply_markup=keyboard)


@Client.on_message(filters.command("plans") & filters.private)
async def plans_command(client: Client, message: Message):
    services = await get_all_services()
    
    if not services:
        await message.reply_text(
            "<b>❌ No plans available at the moment.\n\nPlease check back later!</b>"
        )
        return
    
    text = "<b>💰 All Available Plans:\n\n</b>"
    
    plan_names = {
        "1day": "1 Day",
        "7day": "7 Days",
        "1week": "1 Week",
        "1month": "1 Month",
        "3month": "3 Months",
        "6month": "6 Months",
        "1year": "1 Year",
        "1hour": "1 Hour",
        "24hour": "24 Hours",
        "30min": "30 Minutes",
        "60min": "60 Minutes"
    }
    
    for service in services:
        text += f"<b>🎯 {service.service_name}</b>\n"
        for plan, details in service.plans.items():
            plan_display = plan_names.get(plan, plan)
            price = details.get("price", 0)
            text += f"  • {plan_display} - ₹{price}\n"
        text += "\n"
    
    text += f"<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Browse Services", callback_data="browse_services")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")]
    ])
    
    await message.reply_text(text=text, reply_markup=keyboard)


@Client.on_callback_query(filters.regex("^view_plans$"))
async def view_plans_callback(client: Client, callback_query):
    services = await get_all_services()
    
    if not services:
        await callback_query.answer("❌ No plans available!", show_alert=True)
        return
    
    text = "<b>💰 All Available Plans:\n\n</b>"
    
    plan_names = {
        "1day": "1 Day",
        "7day": "7 Days",
        "1week": "1 Week",
        "1month": "1 Month",
        "3month": "3 Months",
        "6month": "6 Months",
        "1year": "1 Year",
        "1hour": "1 Hour",
        "24hour": "24 Hours",
        "30min": "30 Minutes",
        "60min": "60 Minutes"
    }
    
    for service in services:
        text += f"<b>🎯 {service.service_name}</b>\n"
        for plan, details in service.plans.items():
            plan_display = plan_names.get(plan, plan)
            price = details.get("price", 0)
            text += f"  • {plan_display} - ₹{price}\n"
        text += "\n"
    
    text += f"<blockquote>〽️ Powered by {POWERED_BY}</blockquote>"
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Browse Services", callback_data="browse_services")],
        [InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_start")]
    ])
    
    await callback_query.message.edit_text(text=text, reply_markup=keyboard)
