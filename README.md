# 🤖 Telegram Subscription Bot with UPI/Razorpay Payment Integration

A complete, production-ready Telegram bot for managing paid subscriptions with automated payment processing through Razorpay (supporting UPI, Cards, Net Banking, and Wallets).

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![Pyrogram](https://img.shields.io/badge/Pyrogram-Latest-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-brightgreen.svg)
![Razorpay](https://img.shields.io/badge/Razorpay-Integrated-orange.svg)

## ✨ Features

### 💳 Payment Integration
- **Razorpay Payment Gateway** with webhook automation
- **Multiple Payment Methods**: UPI, Credit/Debit Cards, Net Banking, Wallets
- **Instant Payment Verification** via webhooks
- **Secure Payment Links** generation
- **Test Mode Support** for development

### 📦 Subscription Management
- **Multiple Services** support with custom pricing
- **Flexible Plan Durations**: Daily, Weekly, Monthly, Yearly
- **Auto-expiry Handling** with user removal from groups
- **Subscription Status Tracking**
- **Renewal Reminders**

### 👥 User Features
- Browse available services
- Purchase subscriptions with secure payments
- Check subscription status and expiry
- Automatic invite links to premium groups
- Payment history tracking

### 👨‍💼 Admin Features
- Add/manage services and pricing plans
- Manually add/remove subscriptions
- Broadcast messages to all users
- View comprehensive statistics
- Monitor bot activity

### 🔧 Technical Features
- **Pyrogram** for efficient Telegram API interaction
- **MongoDB** for scalable data storage
- **Async/Await** for high performance
- **aiohttp Web Server** for webhook handling
- **Automatic Background Tasks** for subscription checks
- **Comprehensive Logging** system
- **Docker Support** for easy deployment

---

## 📋 Prerequisites

### Required Accounts & API Keys:

1. **Telegram Bot Token**
   - Create a bot via [@BotFather](https://t.me/BotFather)
   - Use `/newbot` command
   - Save the bot token

2. **Telegram API Credentials**
   - Visit https://my.telegram.org
   - Go to "API Development Tools"
   - Create a new application
   - Save `API_ID` and `API_HASH`

3. **MongoDB Database**
   - Create a free cluster at https://mongodb.com/cloud/atlas
   - Get the connection string (URI)
   - Format: `mongodb+srv://username:password@cluster.mongodb.net/`

4. **Razorpay Account**
   - Sign up at https://razorpay.com
   - Complete KYC verification
   - Get API Keys from Dashboard → Settings → API Keys
   - Save `Key ID` and `Key Secret`

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd telegram-subscription-bot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
nano .env
```

Required variables:
```env
TG_BOT_TOKEN=your_bot_token_here
APP_ID=12345678
API_HASH=your_api_hash_here
OWNER_ID=your_telegram_user_id
DATABASE_URL=mongodb+srv://...
RAZORPAY_KEY_ID=rzp_test_xxxxx
RAZORPAY_SECRET_KEY=your_secret_key
BASE_URL=https://your-deployed-url.com/
```

### 4. Run the Bot

```bash
python3 main.py
```

---

## 🌐 Deployment

### Option 1: Render.com (Recommended - Free Tier Available)

1. **Create New Web Service**
   - Go to [Render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Build Settings**
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`

3. **Add Environment Variables**
   - Go to "Environment" tab
   - Add all variables from `.env.example`
   - **Important**: Set `BASE_URL` to your Render app URL (e.g., `https://your-app.onrender.com/`)

4. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Copy your app URL

5. **Configure Razorpay Webhook**
   - Go to Razorpay Dashboard → Settings → Webhooks
   - Add webhook URL: `https://your-app.onrender.com/payment-success`
   - Enable events: `payment.captured`, `payment_link.paid`

### Option 2: Railway.app

1. **New Project**
   - Visit https://railway.app
   - Click "New Project" → "Deploy from GitHub"
   - Select your repository

2. **Add Environment Variables**
   - Go to Variables tab
   - Add all variables from `.env.example`

3. **Generate Domain**
   - Go to Settings → Generate Domain
   - Copy the URL and set as `BASE_URL`

4. **Configure Webhook**
   - Update Razorpay webhook with your Railway URL

### Option 3: Docker Deployment

```bash
# Build Docker image
docker build -t subscription-bot .

# Run container
docker run -d \
  --env-file .env \
  -p 8080:8080 \
  --name subscription-bot \
  subscription-bot
```

### Option 4: VPS (Ubuntu/Debian)

```bash
# Install dependencies
sudo apt update
sudo apt install python3.12 python3-pip git -y

# Clone and setup
git clone <your-repo>
cd telegram-subscription-bot
pip3 install -r requirements.txt

# Run with screen
screen -S subbot
python3 main.py
# Press Ctrl+A then D to detach

# Or create systemd service (recommended)
sudo nano /etc/systemd/system/subbot.service
```

**systemd service file:**
```ini
[Unit]
Description=Telegram Subscription Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/telegram-subscription-bot
ExecStart=/usr/bin/python3 main.py
Restart=always
EnvironmentFile=/path/to/.env

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable subbot
sudo systemctl start subbot
sudo systemctl status subbot
```

---

## 📚 Bot Commands

### 👤 User Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot and view welcome message |
| `/buyservice` | Browse and purchase available services |
| `/mysub` | Check your active subscription details |
| `/plans` | View all available subscription plans |
| `/help` | Display help information |

### 👨‍💼 Admin Commands

| Command | Description |
|---------|-------------|
| `/addservice` | Add a new service with pricing plans |
| `/broadcast` | Send message to all users |
| `/stats` | View bot statistics |
| `/addsub` | Manually add subscription to a user |
| `/delsub` | Remove user's subscription |

---

## 🔧 Configuration Guide

### Adding a New Service (Admin)

1. Send `/addservice` to the bot
2. Provide service name: `Premium Group Access`
3. Provide description: `Get access to exclusive content and features`
4. Provide group IDs: `-1001234567890` (Bot must be admin in these groups)
5. Provide pricing plans: `1month:99, 3month:249, 6month:449, 1year:799`

Supported durations:
- `1day`, `7day`, `1week`
- `1month`, `3month`, `6month`, `1year`
- `1hour`, `24hour` (for testing)
- `30min`, `60min` (for testing)

### Razorpay Webhook Setup (Critical)

**This is essential for payment automation!**

1. **Login to Razorpay Dashboard**
   - Go to https://dashboard.razorpay.com
   - Navigate to Settings → Webhooks

2. **Create New Webhook**
   - Webhook URL: `https://your-deployed-url.com/payment-success`
   - ⚠️ Must be HTTPS (not HTTP)
   - ⚠️ Must match your `BASE_URL` in environment variables

3. **Select Events**
   - ✅ `payment.captured`
   - ✅ `payment_link.paid`

4. **Save and Activate**
   - Webhook status should show "Active"

### Testing Payments

Use Razorpay Test Mode for testing:

**Test Card:**
- Card Number: `4111 1111 1111 1111`
- CVV: Any 3 digits
- Expiry: Any future date
- OTP: `1234`

**Test UPI:**
- UPI ID: `success@razorpay`

---

## 📊 Database Structure

### Collections

1. **users**
   - Stores user information
   - Fields: `user_id`, `joined_at`

2. **services**
   - Stores available services
   - Fields: `service_name`, `description`, `group_ids`, `plans`, `created_at`

3. **subscriptions**
   - Tracks active subscriptions
   - Fields: `user_id`, `service_id`, `pay_id`, `expiry`, `added_at`

4. **temps**
   - Temporary payment data
   - Fields: `user_id`, `service_id`, `plan_duration`, `order_id`

---

## 🔍 Troubleshooting

### Bot Not Receiving Payments

1. **Check Webhook Status**
   - Razorpay Dashboard → Webhooks
   - Ensure status is "Active"

2. **Verify BASE_URL**
   - Must match your deployed app URL
   - Must use HTTPS
   - Must end with `/`

3. **Check Logs**
   - Look for webhook errors in `madxbotz.txt`

### Users Can't Join Groups

1. **Bot Admin Permissions**
   - Bot must be admin in all service groups
   - Required permissions: "Invite users via link"

2. **Group ID Format**
   - Must include `-100` prefix for supergroups
   - Example: `-1001234567890`

### Database Connection Issues

1. **Check MongoDB URI**
   - Ensure correct format
   - Whitelist your server IP in MongoDB Atlas

2. **Database Name**
   - Verify `DATABASE_NAME` in config

---

## 🛡️ Security Best Practices

1. **Environment Variables**
   - Never commit `.env` to version control
   - Use `.env.example` as template only

2. **Razorpay Keys**
   - Use Test Mode keys for development
   - Switch to Live Mode only when ready for production
   - Keep Secret Key confidential

3. **Admin Access**
   - Add only trusted user IDs to `ADMINS`
   - Regularly review admin list

4. **Bot Token**
   - Never share your bot token
   - Revoke and regenerate if compromised

---

## 📈 Scaling & Performance

### Database Optimization
- MongoDB Atlas provides automatic scaling
- Consider upgrading cluster for high traffic

### Bot Performance
- Adjust `TG_BOT_WORKERS` for concurrent processing
- Default: 4 workers (suitable for most cases)

### Webhook Reliability
- Razorpay retries failed webhooks automatically
- Monitor webhook logs regularly

---

## 🤝 Support & Contribution

### Getting Help
- Check `SETUP_GUIDE.md` for detailed documentation
- Review error logs in `madxbotz.txt`
- Open an issue on GitHub

### Contributing
- Fork the repository
- Create a feature branch
- Submit a pull request

---

## 📄 License

This project is open source and available under the MIT License.

---

## 🙏 Credits

Built with:
- [Pyrogram](https://docs.pyrogram.org) - Telegram MTProto API framework
- [Razorpay](https://razorpay.com) - Payment gateway
- [MongoDB](https://www.mongodb.com) - Database
- [aiohttp](https://docs.aiohttp.org) - Async HTTP server

---

## 📞 Contact

For support or queries, contact: [Your Contact Information]

---

**⭐ Star this repository if you find it useful!**
