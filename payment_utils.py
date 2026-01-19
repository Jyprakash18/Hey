import qrcode
from io import BytesIO
import razorpay
from config import RAZORPAY_KEY_ID, RAZORPAY_SECRET_KEY, LOGGER


razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_SECRET_KEY))


def generate_upi_link(upi_id: str, amount: float, name: str, note: str = "Payment") -> str:
    """
    Generate UPI deep link for payment
    
    Args:
        upi_id: UPI ID (e.g., merchant@paytm)
        amount: Payment amount in INR
        name: Payee name
        note: Payment note/description
    
    Returns:
        UPI deep link string
    """
    upi_link = f"upi://pay?pa={upi_id}&pn={name}&am={amount}&cu=INR&tn={note}"
    return upi_link


def generate_upi_qr(upi_id: str, amount: float, name: str, note: str = "Payment") -> BytesIO:
    """
    Generate UPI QR code for payment
    
    Args:
        upi_id: UPI ID (e.g., merchant@paytm)
        amount: Payment amount in INR
        name: Payee name
        note: Payment note/description
    
    Returns:
        BytesIO object containing QR code image
    """
    upi_link = generate_upi_link(upi_id, amount, name, note)
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(upi_link)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return buffer


async def create_razorpay_payment_link(
    amount: float,
    description: str,
    customer_name: str,
    callback_url: str
) -> dict:
    """
    Create a Razorpay payment link
    
    Args:
        amount: Amount in INR
        description: Payment description
        customer_name: Customer name
        callback_url: URL to redirect after payment
    
    Returns:
        Dictionary containing payment link details
    """
    try:
        payment_link = razorpay_client.payment_link.create({
            "amount": int(amount * 100),
            "currency": "INR",
            "description": description,
            "customer": {
                "name": customer_name,
                "contact": "+919999999999",
                "email": "customer@example.com"
            },
            "notify": {
                "sms": False,
                "email": False
            },
            "reminder_enable": False,
            "callback_url": callback_url,
            "callback_method": "get"
        })
        
        return {
            "success": True,
            "payment_link_id": payment_link["id"],
            "payment_url": payment_link["short_url"],
            "amount": amount
        }
    except Exception as e:
        LOGGER(__name__).error(f"Error creating payment link: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


async def verify_payment(payment_id: str) -> bool:
    """
    Verify if a payment is successful
    
    Args:
        payment_id: Razorpay payment ID
    
    Returns:
        True if payment is successful, False otherwise
    """
    try:
        payment = razorpay_client.payment.fetch(payment_id)
        return payment["status"] == "captured"
    except Exception as e:
        LOGGER(__name__).error(f"Error verifying payment: {str(e)}")
        return False


async def get_payment_details(payment_id: str) -> dict:
    """
    Get detailed information about a payment
    
    Args:
        payment_id: Razorpay payment ID
    
    Returns:
        Dictionary containing payment details
    """
    try:
        payment = razorpay_client.payment.fetch(payment_id)
        return {
            "success": True,
            "payment_id": payment["id"],
            "amount": payment["amount"] / 100,
            "currency": payment["currency"],
            "status": payment["status"],
            "method": payment.get("method", "unknown"),
            "created_at": payment["created_at"]
        }
    except Exception as e:
        LOGGER(__name__).error(f"Error fetching payment details: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


def calculate_subscription_expiry(duration: str) -> int:
    """
    Calculate subscription expiry timestamp based on duration
    
    Args:
        duration: Duration string (e.g., "1month", "7day")
    
    Returns:
        Number of seconds for the duration
    """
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
    
    return duration_map.get(duration, 0)


def format_price(amount: float) -> str:
    """
    Format price in Indian Rupees
    
    Args:
        amount: Amount in INR
    
    Returns:
        Formatted price string
    """
    return f"₹{amount:,.2f}"
