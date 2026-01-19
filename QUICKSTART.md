# ⚡ Quick Start Guide

Get your Telegram Subscription Bot running in 5 minutes!

---

## 🎯 What You'll Need

- [ ] Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- [ ] Telegram API ID & Hash (from [my.telegram.org](https://my.telegram.org))
- [ ] MongoDB Database (free from [MongoDB Atlas](https://mongodb.com/cloud/atlas))
- [ ] Razorpay Account (from [razorpay.com](https://razorpay.com))

---

## 🚀 Local Setup (Development)

### Step 1: Clone & Install

```bash
# Clone repository
git clone <your-repo-url>
cd telegram-subscription-bot

# Install dependencies
pip install -r requirements.txt

# Or use the setup script
chmod +x setup.sh
./setup.sh
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Minimum required variables:**

```env
TG_BOT_TOKEN=1234567890:ABCdefGhIjKlmNoPQRsTUVwxyZ
APP_ID=12345678
API_HASH=abcdef1234567890abcdef1234567890
OWNER_ID=123456789
DATABASE_URL=mongodb+srv://user:pass@cluster.mongodb.net/
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxxx
RAZORPAY_SECRET_KEY=your_secret_key
BASE_URL=http://localhost:8080/
ADMINS=123456789
LOG_CHAT=-1001234567890
```

### Step 3: Run Bot

```bash
python main.py
```

You should see:
```
Bot Running..!
```

---

## ☁️ Cloud Deployment (Production)

### Render.com (Recommended - Free Tier)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Render**
   - Go to [Render.com](https://render.com)
   - New → Web Service
   - Connect GitHub repo
   - Add environment variables
   - Deploy!

3. **Configure Webhook**
   - Copy your Render URL
   - Add webhook in Razorpay: `https://your-app.onrender.com/payment-success`

📖 **Detailed Guide**: See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

---

## 🧪 Testing Your Bot

### 1. Start the Bot

Open Telegram → Search for your bot → Send `/start`

### 2. Add a Test Service (Admin Only)

```
/addservice

Service name: Premium Group
Description: Access to exclusive content
Group IDs: -1001234567890
Plans: 1day:10, 1month:99, 3month:249
```

**Note**: Create a test group, add your bot as admin, get group ID using [@userinfobot](https://t.me/userinfobot)

### 3. Test Payment Flow

```
/buyservice
→ Select service
→ Choose plan
→ Click "Pay Now"
```

**Razorpay Test Credentials:**
- Card: `4111 1111 1111 1111`
- CVV: `123`
- Expiry: Any future date
- OTP: `1234`

### 4. Check Subscription

```
/mysub
```

You should see your active subscription with invite link!

---

## 📱 User Workflow

```
1. User sends /start
2. Bot shows welcome with buttons
3. User clicks "Browse Services"
4. User selects a service
5. User chooses a plan
6. User clicks "Pay Now"
7. User completes payment (UPI/Card/etc)
8. Webhook confirms payment
9. Bot adds subscription to database
10. User gets invite link via /mysub
11. User joins premium group
```

---

## 👨‍💼 Admin Commands

| Command | Usage |
|---------|-------|
| `/addservice` | Add new service with plans |
| `/broadcast <message>` | Send to all users |
| `/stats` | View bot statistics |
| `/addsub` | Manually add subscription |
| `/delsub` | Remove subscription |

---

## 🔧 Configuration

### Environment Variables

**Required:**
- `TG_BOT_TOKEN` - Your Telegram bot token
- `APP_ID` - Telegram API ID
- `API_HASH` - Telegram API Hash
- `OWNER_ID` - Your Telegram user ID
- `DATABASE_URL` - MongoDB connection string
- `RAZORPAY_KEY_ID` - Razorpay Key ID
- `RAZORPAY_SECRET_KEY` - Razorpay Secret Key

**Optional:**
- `PORT` - Server port (default: 8080)
- `TG_BOT_WORKERS` - Number of workers (default: 4)
- `IMG_URL` - Welcome image URL
- `POWERED_BY` - Your channel/brand name

### Database Collections

The bot automatically creates these MongoDB collections:

- **users** - All bot users
- **services** - Available services and plans
- **subscriptions** - Active subscriptions
- **temps** - Temporary payment data

---

## 🎨 Customization

### Change Welcome Message

Edit `plugins/start.py`:

```python
welcome_text = f"""<b>👋 Welcome {message.from_user.first_name}!

Your custom welcome message here...
</b>"""
```

### Change Payment Plans

When adding service via `/addservice`, use:

```
Daily: 1day:10, 7day:60
Weekly: 1week:50, 4week:180
Monthly: 1month:99, 3month:249, 6month:449
Yearly: 1year:799
```

### Change Bot Image

Update `IMG_URL` in `.env`:

```env
IMG_URL=https://your-image-url.jpg
```

---

## 🐛 Common Issues

### Bot Not Starting

**Check:**
- All environment variables are set
- MongoDB connection string is correct
- Bot token is valid

**Fix:**
```bash
# Test MongoDB connection
python -c "from database.database import db; print('DB Connected!')"

# Check logs
tail -f madxbotz.txt
```

### Payments Not Working

**Check:**
- Webhook URL is correct in Razorpay
- BASE_URL matches your deployment URL
- Razorpay keys are correct (Test vs Live mode)

**Fix:**
1. Go to Razorpay Dashboard → Webhooks
2. Verify URL: `https://your-app.onrender.com/payment-success`
3. Check events: `payment.captured`, `payment_link.paid`
4. Test with Razorpay test card

### Users Can't Join Groups

**Check:**
- Bot is admin in the group
- Bot has "Invite users via link" permission
- Group ID is correct (with `-100` prefix)

**Fix:**
1. Add bot to group
2. Promote to admin
3. Enable invite permission
4. Get group ID from [@userinfobot](https://t.me/userinfobot)

---

## 📚 Documentation

- **Complete Setup**: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- **Deployment**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- **Full Features**: [README.md](README.md)

---

## 🆘 Getting Help

**Found a bug?**
- Check logs: `madxbotz.txt`
- Review troubleshooting section above
- Open GitHub issue

**Need feature?**
- Check roadmap
- Submit feature request
- Contribute via PR

---

## ✅ Checklist Before Going Live

- [ ] Bot responds to `/start`
- [ ] Test payment completes successfully
- [ ] Webhook receives payment notifications
- [ ] User gets invite link after payment
- [ ] Subscription expires correctly
- [ ] Admin commands work
- [ ] All environment variables set
- [ ] MongoDB connection stable
- [ ] Razorpay in Live Mode (for production)
- [ ] Bot added as admin in all groups

---

## 🎉 You're Ready!

Your bot is now ready to monetize your Telegram groups! 

**Next Steps:**
1. Add your real services
2. Set actual pricing
3. Promote your bot
4. Monitor with `/stats`

Happy automating! 🚀
