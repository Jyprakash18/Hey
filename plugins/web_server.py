from aiohttp import web
from plugins import routes
from database.database import get_temp_payment, delete_temp_payment, add_subscription, get_service
from config import LOGGER
import time


@routes.post("/payment-success")
async def payment_success_handler(request):
    try:
        data = await request.post()
        
        razorpay_payment_id = data.get("razorpay_payment_id")
        razorpay_payment_link_status = data.get("razorpay_payment_link_status")
        razorpay_payment_link_id = data.get("razorpay_payment_link_id")
        
        LOGGER(__name__).info(f"Payment webhook received: {data}")
        
        if razorpay_payment_link_status == "paid":
            temp_payment = await get_temp_payment(razorpay_payment_link_id)
            
            if temp_payment:
                user_id = temp_payment.user_id
                service_id = temp_payment.service_id
                plan_duration = temp_payment.plan_duration
                
                service = await get_service(service_id)
                
                if service and plan_duration in service.plans:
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
                    
                    duration_seconds = duration_map.get(plan_duration, 0)
                    expiry_time = time.time() + duration_seconds
                    
                    await add_subscription(
                        user_id=user_id,
                        service_id=service_id,
                        pay_id=razorpay_payment_id,
                        expiry=expiry_time
                    )
                    
                    await delete_temp_payment(temp_payment.pk)
                    
                    LOGGER(__name__).info(f"Subscription added for user {user_id}")
                    
                    return web.Response(
                        text=f"Payment successful! Your subscription has been activated. Return to the bot to get your invite link.",
                        status=200
                    )
        
        return web.Response(text="Payment processing", status=200)
        
    except Exception as e:
        LOGGER(__name__).error(f"Error processing payment webhook: {str(e)}")
        return web.Response(text="Error processing payment", status=500)


async def web_server():
    web_app = web.Application(client_max_size=30000000)
    web_app.add_routes(routes)
    return web_app
