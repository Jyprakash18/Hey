# 🚀 Complete Deployment Guide for Render.com

This guide will walk you through deploying your Telegram Subscription Bot to Render.com (Free Tier Available).

---

## 📋 Prerequisites

Before starting, ensure you have:

1. ✅ GitHub account
2. ✅ Render.com account (sign up at https://render.com)
3. ✅ Telegram Bot Token (from @BotFather)
4. ✅ Telegram API credentials (API_ID and API_HASH from https://my.telegram.org)
5. ✅ MongoDB Atlas account with database created
6. ✅ Razorpay account with API keys

---

## 🔧 Step 1: Prepare Your Repository

### 1.1 Fork or Clone This Repository

```bash
git clone <your-repository-url>
cd telegram-subscription-bot
```

### 1.2 Push to GitHub

If not already on GitHub:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/your-repo.git
git push -u origin main
```

---

## 🌐 Step 2: Create MongoDB Database

### 2.1 Sign Up for MongoDB Atlas

1. Go to https://mongodb.com/cloud/atlas
2. Click "Try Free"
3. Sign up with Google/Email

### 2.2 Create a Cluster

1. Choose "FREE" tier (M0 Sandbox)
2. Select a cloud provider and region (closest to your users)
3. Cluster name: `SubscriptionBot` (or any name)
4. Click "Create"

### 2.3 Create Database User

1. Go to "Database Access" → "Add New Database User"
2. Username: `botuser`
3. Password: Generate a strong password (save it!)
4. Database User Privileges: "Read and write to any database"
5. Click "Add User"

### 2.4 Whitelist IP Address

1. Go to "Network Access" → "Add IP Address"
2. Click "Allow Access from Anywhere" (for development)
3. Click "Confirm"

### 2.5 Get Connection String

1. Go to "Database" → Click "Connect"
2. Choose "Connect your application"
3. Driver: Python, Version: 3.12 or later
4. Copy the connection string:
   ```
   mongodb+srv://botuser:<password>@subscriptionbot.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```
5. Replace `<password>` with your actual password
6. Save this connection string - you'll need it!

---

## 💳 Step 3: Setup Razorpay

### 3.1 Create Razorpay Account

1. Go to https://razorpay.com
2. Sign up for a new account
3. Complete email verification

### 3.2 Switch to Test Mode

1. In the dashboard, toggle to "Test Mode" (top bar)
2. This allows testing without real money

### 3.3 Get API Keys

1. Go to Settings → API Keys
2. Click "Generate Test Keys" (or Regenerate)
3. Save both:
   - Key ID: `rzp_test_xxxxxxxxxxxxx`
   - Key Secret: `xxxxxxxxxxxxxxxxxxxxxx`

⚠️ **Important**: Keep these keys confidential!

---

## 🤖 Step 4: Setup Telegram Bot

### 4.1 Create Bot with BotFather

1. Open Telegram and search for `@BotFather`
2. Send `/newbot`
3. Choose a name: `My Subscription Bot`
4. Choose a username: `mysubscription_bot` (must end with 'bot')
5. Save the bot token: `1234567890:ABCdefGhIjKlmNoPQRsTUVwxyZ`

### 4.2 Get Telegram API Credentials

1. Go to https://my.telegram.org
2. Login with your phone number
3. Click "API Development Tools"
4. Create a new application:
   - App title: `Subscription Bot`
   - Short name: `subbot`
   - Platform: Other
5. Save:
   - API ID: `12345678`
   - API Hash: `abcdef1234567890abcdef1234567890`

### 4.3 Get Your User ID

1. Open Telegram
2. Search for `@userinfobot`
3. Send `/start`
4. Save your user ID: `123456789`

---

## 🎯 Step 5: Deploy to Render

### 5.1 Create New Web Service

1. Go to https://render.com
2. Click "Dashboard" → "New +" → "Web Service"
3. Connect your GitHub repository
4. Select the repository with your bot code

### 5.2 Configure Build Settings

- **Name**: `telegram-subscription-bot` (or any name)
- **Region**: Choose closest to your users
- **Branch**: `main`
- **Runtime**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python main.py`
- **Instance Type**: `Free`

### 5.3 Add Environment Variables

Click "Advanced" → "Add Environment Variable"

Add each of these variables:

| Key | Value | Example |
|-----|-------|---------|
| `TG_BOT_TOKEN` | Your bot token from BotFather | `1234567890:ABCdef...` |
| `APP_ID` | Your Telegram API ID | `12345678` |
| `API_HASH` | Your Telegram API Hash | `abcdef123...` |
| `OWNER_ID` | Your Telegram user ID | `123456789` |
| `DATABASE_URL` | MongoDB connection string | `mongodb+srv://...` |
| `DATABASE_NAME` | Database name | `subsmanage` |
| `RAZORPAY_KEY_ID` | Razorpay Key ID | `rzp_test_xxxxx` |
| `RAZORPAY_SECRET_KEY` | Razorpay Secret Key | `your_secret_key` |
| `PORT` | Port number | `8080` |
| `BASE_URL` | Leave empty for now | (will add after deploy) |
| `ADMINS` | Your user ID | `123456789` |
| `AUTHS` | Authorized user IDs | `123456789` |
| `LOG_CHAT` | Log channel/group ID | `-1001234567890` |
| `IMG_URL` | Welcome image URL | `https://envs.sh/05W.jpg` |
| `POWERED_BY` | Your channel username | `@YourChannel` |
| `TG_BOT_WORKERS` | Number of workers | `4` |

**Important Notes:**
- For `LOG_CHAT`: Create a private channel, add your bot as admin, get channel ID (forward a message to @userinfobot)
- For `ADMINS` and `AUTHS`: Use space-separated user IDs: `123456789 987654321`

### 5.4 Deploy

1. Click "Create Web Service"
2. Wait for deployment to complete (2-5 minutes)
3. You'll see "Your service is live" when ready

### 5.5 Update BASE_URL

1. Copy your Render app URL (e.g., `https://telegram-subscription-bot.onrender.com`)
2. Go to "Environment" tab
3. Find `BASE_URL` variable
4. Update value to: `https://telegram-subscription-bot.onrender.com/` (with trailing slash)
5. Click "Save Changes"
6. Service will auto-redeploy

---

## 🔗 Step 6: Configure Razorpay Webhook

This is **CRITICAL** for payment automation!

### 6.1 Login to Razorpay Dashboard

1. Go to https://dashboard.razorpay.com
2. Ensure you're in "Test Mode"

### 6.2 Create Webhook

1. Go to Settings → Webhooks
2. Click "Create New Webhook"
3. Webhook URL: `https://telegram-subscription-bot.onrender.com/payment-success`
   - Replace with your actual Render URL
   - Must use HTTPS
   - Must end with `/payment-success`
4. Active Events - Select:
   - ✅ `payment.captured`
   - ✅ `payment_link.paid`
5. Secret: Leave empty (or note it down if generated)
6. Click "Create Webhook"

### 6.3 Verify Webhook Status

1. Webhook should show "Active" status
2. Test webhook by creating a test payment later

---

## 🧪 Step 7: Test Your Bot

### 7.1 Start Bot

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. You should see the welcome message!

### 7.2 Add a Test Service (Admin)

1. Send `/addservice`
2. Service name: `Test Premium Group`
3. Description: `Access to premium features`
4. Group IDs: Your test group ID (create a group, add bot as admin, get ID)
5. Plans: `1hour:1, 1day:5, 1month:99`
6. Bot confirms service added

### 7.3 Test Payment Flow

1. Send `/buyservice`
2. Select your test service
3. Choose a plan
4. Click "Pay Now"
5. Use Razorpay test credentials:
   - **Card**: `4111 1111 1111 1111`
   - **CVV**: `123`
   - **Expiry**: Any future date
   - **OTP**: `1234`
6. Complete payment
7. Return to bot
8. Send `/mysub` - you should see your active subscription!

### 7.4 Test UPI Payment

For UPI testing:
- UPI ID: `success@razorpay`
- This will simulate successful payment

---

## 📊 Step 8: Monitor Your Bot

### 8.1 Render Logs

1. Go to Render Dashboard → Your Service
2. Click "Logs" tab
3. Monitor real-time logs

### 8.2 Check Database

1. Go to MongoDB Atlas
2. Click "Browse Collections"
3. You should see:
   - `users` - All bot users
   - `services` - Your services
   - `subscriptions` - Active subscriptions
   - `temps` - Temporary payment data

### 8.3 Razorpay Dashboard

1. Go to Razorpay Dashboard
2. View payments, webhooks, and analytics

---

## 🎉 Step 9: Go Live (Optional)

When ready for production:

### 9.1 Switch Razorpay to Live Mode

1. Complete KYC verification in Razorpay
2. Go to Settings → API Keys
3. Switch to "Live Mode"
4. Generate Live API Keys
5. Update `RAZORPAY_KEY_ID` and `RAZORPAY_SECRET_KEY` in Render

### 9.2 Update Webhook

1. Create new webhook with Live Mode credentials
2. Use same URL: `https://your-app.onrender.com/payment-success`

### 9.3 Test Everything

1. Make a small real payment to test
2. Verify subscription is added
3. Check group access works

---

## 🔍 Troubleshooting

### Bot Not Responding

1. **Check Render Logs**
   - Look for errors in deployment logs
   - Check if service is running

2. **Verify Environment Variables**
   - All required variables are set
   - No typos in values

3. **Test Telegram API**
   - Verify bot token is correct
   - Check API_ID and API_HASH

### Payments Not Working

1. **Check Webhook Status**
   - Razorpay Dashboard → Webhooks
   - Should show "Active"

2. **Verify BASE_URL**
   - Must match your Render URL exactly
   - Must use HTTPS
   - Must end with `/`

3. **Check Razorpay Keys**
   - Verify Key ID and Secret are correct
   - Ensure you're in correct mode (Test/Live)

### Database Connection Issues

1. **Check MongoDB Connection String**
   - Verify password is correct
   - Check IP whitelist includes 0.0.0.0/0

2. **Test Connection**
   - Use MongoDB Compass to test connection

### Users Can't Join Groups

1. **Bot Permissions**
   - Bot must be admin in all service groups
   - Required permission: "Invite users via link"

2. **Group ID Format**
   - Must include `-100` prefix for supergroups
   - Example: `-1001234567890`

---

## 📈 Scaling

### Free Tier Limitations

Render Free Tier:
- Spins down after 15 minutes of inactivity
- 750 hours/month free
- Shared CPU and RAM

### Upgrade Options

For production use:
1. **Render Starter Plan**: $7/month
   - Always on
   - Dedicated resources
   - Better performance

2. **VPS Hosting**: $5-20/month
   - Full control
   - Better for high traffic

---

## 🎓 Next Steps

1. **Customize Bot**
   - Update welcome message in `plugins/start.py`
   - Change IMG_URL to your image
   - Update POWERED_BY to your channel

2. **Add More Services**
   - Use `/addservice` to add services
   - Configure pricing plans

3. **Promote Your Bot**
   - Share in relevant Telegram groups
   - Create promotional material

4. **Monitor Performance**
   - Check logs regularly
   - Monitor payment success rate
   - Track user growth

---

## 🆘 Getting Help

If you encounter issues:

1. **Check Documentation**
   - Read `README.md`
   - Review `SETUP_GUIDE.md`

2. **Review Logs**
   - Render logs
   - `madxbotz.txt` log file

3. **Common Issues**
   - See Troubleshooting section above

4. **Contact Support**
   - Open GitHub issue
   - Join support channel

---

## 🎉 Congratulations!

Your Telegram Subscription Bot is now live on Render! 

Test it thoroughly before going live with real payments. Happy automating! 🚀
