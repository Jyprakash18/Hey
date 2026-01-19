# 📁 Project Structure

Complete overview of the Telegram Subscription Bot architecture and file organization.

---

## 🗂️ Directory Structure

```
telegram-subscription-bot/
├── 📄 main.py                  # Entry point
├── 📄 bot.py                   # Main bot class
├── 📄 config.py                # Configuration management
├── 📄 helper_func.py           # Helper functions
├── 📄 payment_utils.py         # Payment utility functions
├── 📄 scheduler.py             # Background task scheduler
├── 📄 requirements.txt         # Python dependencies
├── 📄 .env.example             # Environment variables template
├── 📄 .gitignore               # Git ignore rules
├── 📄 Dockerfile               # Docker container config
├── 📄 docker-compose.yml       # Docker Compose config
├── 📄 render.yaml              # Render deployment config
├── 📄 setup.sh                 # Setup script
├── 📄 README.md                # Main documentation
├── 📄 QUICKSTART.md            # Quick start guide
├── 📄 SETUP_GUIDE.md           # Detailed setup guide
├── 📄 DEPLOYMENT_GUIDE.md      # Deployment instructions
├── 📄 PROJECT_STRUCTURE.md     # This file
│
├── 📁 database/                # Database models
│   ├── __init__.py
│   └── database.py             # MongoDB models & operations
│
└── 📁 plugins/                 # Bot handlers & features
    ├── __init__.py             # Plugin initialization
    ├── web_server.py           # Web server & webhooks
    ├── start.py                # Start & help commands
    ├── subscription.py         # Subscription management
    ├── admin.py                # Admin commands
    └── funct_manage.py         # Background functions
```

---

## 📄 File Descriptions

### Core Files

#### `main.py`
- **Purpose**: Application entry point
- **Functions**:
  - Initialize Bot instance
  - Start Pyrogram client
- **Usage**: `python main.py`

#### `bot.py`
- **Purpose**: Main bot class extending Pyrogram Client
- **Key Features**:
  - Pyrogram client configuration
  - Plugin system initialization
  - Web server startup
  - Background task management
- **Key Methods**:
  - `__init__()` - Configure bot
  - `start()` - Start bot and services
  - `stop()` - Graceful shutdown

#### `config.py`
- **Purpose**: Centralized configuration management
- **Components**:
  - Environment variable loading
  - Logging configuration
  - Default settings
  - Admin/Auth user lists
- **Key Variables**:
  - `TG_BOT_TOKEN` - Telegram bot token
  - `APP_ID`, `API_HASH` - Telegram API credentials
  - `DB_URI`, `DB_NAME` - Database configuration
  - `RAZORPAY_KEY_ID`, `RAZORPAY_SECRET_KEY` - Payment gateway
  - `BASE_URL` - Webhook base URL
  - `ADMINS`, `AUTHS` - Authorized users

#### `helper_func.py`
- **Purpose**: Utility functions used across the bot
- **Key Functions**:
  - `check_subs_dtl()` - Periodic subscription checks
  - `ping_server()` - Keep server alive
  - `get_readable_time()` - Format time durations
  - `get_remaining_time()` - Calculate subscription time left
  - `is_user_banned()` - Check user ban status
  - `format_remaining_time()` - Format timedelta

---

### Payment & Scheduling

#### `payment_utils.py`
- **Purpose**: Payment-related utilities
- **Key Functions**:
  - `generate_upi_link()` - Create UPI deep links
  - `generate_upi_qr()` - Generate UPI QR codes
  - `create_razorpay_payment_link()` - Create payment links
  - `verify_payment()` - Verify payment status
  - `get_payment_details()` - Fetch payment info
  - `calculate_subscription_expiry()` - Calculate expiry
  - `format_price()` - Format currency

#### `scheduler.py`
- **Purpose**: Background task scheduling
- **Key Functions**:
  - `check_expiring_subscriptions()` - Send renewal reminders
  - `cleanup_expired_subscriptions()` - Remove expired subs
  - `subscription_renewal_reminder_task()` - Reminder task (runs every 6h)
  - `subscription_cleanup_task()` - Cleanup task (runs hourly)
  - `daily_stats_task()` - Daily statistics (runs at midnight)
  - `start_scheduled_tasks()` - Initialize all tasks

---

### Database

#### `database/database.py`
- **Purpose**: Database models and operations
- **Models** (using umongo):
  - `Users` - User information
  - `Services` - Available services
  - `Subscriptions` - Active subscriptions
  - `Temps` - Temporary payment data
- **Key Functions**:
  - User operations: `add_user()`, `get_all_users()`
  - Service operations: `add_service()`, `get_service()`, `get_all_services()`
  - Subscription operations: `add_subscription()`, `get_user_subscriptions()`, `delete_subscription()`
  - Temp operations: `add_temp_payment()`, `get_temp_payment()`, `delete_temp_payment()`
  - Stats: `get_total_users_count()`, `get_total_services_count()`, `get_total_subscriptions_count()`

---

### Plugins (Handlers)

#### `plugins/__init__.py`
- **Purpose**: Plugin system initialization
- **Components**:
  - Route definitions
  - Root endpoint handler
  - Web server factory

#### `plugins/web_server.py`
- **Purpose**: Web server and webhook handling
- **Endpoints**:
  - `POST /payment-success` - Razorpay payment webhook
- **Key Functions**:
  - `payment_success_handler()` - Process payment notifications
  - `web_server()` - Create aiohttp app

#### `plugins/start.py`
- **Purpose**: Start and help command handlers
- **Commands**:
  - `/start` - Welcome message with inline keyboard
  - `/help` - Help documentation
- **Callbacks**:
  - `back_to_start` - Return to main menu
  - `help_menu` - Show help

#### `plugins/subscription.py`
- **Purpose**: Subscription purchase and management
- **Commands**:
  - `/buyservice` - Browse and purchase services
  - `/mysub` - View active subscriptions
  - `/plans` - View all available plans
- **Callbacks**:
  - `browse_services` - List services
  - `service_{id}` - Service details
  - `buy_{service_id}_{plan}` - Initiate purchase
  - `my_subscriptions` - View subscriptions
  - `view_plans` - Show plans
- **Key Functions**:
  - Create Razorpay payment links
  - Generate invite links
  - Display subscription status

#### `plugins/admin.py`
- **Purpose**: Administrative commands
- **Commands** (Admin only):
  - `/addservice` - Add new service (multi-step)
  - `/broadcast` - Send message to all users
  - `/stats` - View bot statistics
  - `/addsub` - Manually add subscription (multi-step)
  - `/delsub` - Delete user subscription (multi-step)
- **State Management**:
  - Multi-step command flows
  - User state tracking
- **Key Functions**:
  - Service creation wizard
  - Bulk messaging
  - Manual subscription management

#### `plugins/funct_manage.py`
- **Purpose**: Background subscription management
- **Key Functions**:
  - `remove_expired_subscriptions()` - Cleanup task (runs hourly)
  - `remove_from_db()` - Remove users from groups on expiry

---

## 🔄 Data Flow

### User Registration Flow

```
User sends /start
    ↓
start.py: start_command()
    ↓
database.py: add_user()
    ↓
MongoDB: users collection
    ↓
Send welcome message
```

### Payment Flow

```
User: /buyservice
    ↓
subscription.py: buy_service_command()
    ↓
User selects service
    ↓
subscription.py: service_details_callback()
    ↓
User selects plan
    ↓
subscription.py: buy_plan_callback()
    ↓
payment_utils.py: create_razorpay_payment_link()
    ↓
Razorpay API: Create payment link
    ↓
database.py: add_temp_payment()
    ↓
Send payment link to user
    ↓
User completes payment
    ↓
Razorpay webhook: /payment-success
    ↓
web_server.py: payment_success_handler()
    ↓
database.py: get_temp_payment()
    ↓
database.py: add_subscription()
    ↓
database.py: delete_temp_payment()
    ↓
User: /mysub
    ↓
subscription.py: my_subscription_command()
    ↓
Generate invite link
```

### Subscription Expiry Flow

```
scheduler.py: subscription_cleanup_task()
    ↓
(Runs every hour)
    ↓
database.py: get_all_subscriptions()
    ↓
Check expiry timestamp
    ↓
If expired:
    ↓
funct_manage.py: remove_from_db()
    ↓
Remove user from group
    ↓
database.py: delete_subscription()
    ↓
Send expiry notification
```

---

## 🔌 Plugin System

Pyrogram's plugin system automatically loads all handlers from the `plugins/` directory.

### How It Works

1. **Auto-discovery**: Pyrogram scans `plugins/` folder
2. **Handler Registration**: Decorators register handlers
   - `@Client.on_message()` - Message handlers
   - `@Client.on_callback_query()` - Button callbacks
3. **Filter System**: Handlers use filters
   - `filters.command()` - Command filters
   - `filters.private` - Private chat only
   - `filters.user()` - Specific users
   - `filters.regex()` - Pattern matching

### Example Handler

```python
from pyrogram import Client, filters

@Client.on_message(filters.command("start") & filters.private)
async def start_command(client: Client, message: Message):
    await message.reply_text("Hello!")
```

---

## 🗄️ Database Schema

### Collections

#### `users`
```json
{
  "_id": 123456789,              // Telegram user ID
  "joined_at": 1704067200.0      // Unix timestamp
}
```

#### `services`
```json
{
  "_id": ObjectId("..."),
  "service_name": "Premium Group",
  "description": "Access to premium content",
  "group_ids": [-1001234567890],
  "plans": {
    "1month": {"price": 99},
    "3month": {"price": 249}
  },
  "created_at": 1704067200.0
}
```

#### `subscriptions`
```json
{
  "_id": ObjectId("..."),
  "user_id": 123456789,
  "service_id": ObjectId("..."),
  "pay_id": "pay_xxxxxxxxxxxxx",
  "expiry": 1706659200.0,       // Unix timestamp
  "added_at": 1704067200.0
}
```

#### `temps`
```json
{
  "_id": ObjectId("..."),
  "user_id": 123456789,
  "service_id": ObjectId("..."),
  "plan_duration": "1month",
  "order_id": "plink_xxxxxxxxxxxxx"
}
```

---

## 🌐 Web Server

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Health check / status |
| POST | `/payment-success` | Razorpay webhook |

### aiohttp Integration

The bot runs an embedded aiohttp web server alongside the Telegram bot:

```python
# In bot.py
app = web.AppRunner(await web_server())
await app.setup()
await web.TCPSite(app, "0.0.0.0", PORT).start()
```

---

## 🔐 Security Considerations

### Environment Variables
- Never commit `.env` to version control
- Use `.env.example` as template
- Rotate keys periodically

### Admin Access
- Admins defined in `config.py`
- Commands protected with `filters.user(ADMINS)`
- Owner ID has special privileges

### Payment Security
- Razorpay handles all payment processing
- Webhook verification (can be enhanced with signature verification)
- No sensitive payment data stored

### Database Security
- MongoDB Atlas provides encryption at rest
- Use strong passwords
- Whitelist IPs when possible

---

## 🚀 Deployment Architecture

### Components

```
User (Telegram)
    ↓
Telegram Bot API
    ↓
Your Bot (Pyrogram)
    ├── Message Handlers
    ├── Background Tasks
    └── Web Server (aiohttp)
        ↓
    Razorpay Webhook
        ↓
MongoDB Atlas
```

### Background Tasks

1. **ping_server()** - Every 2 minutes
   - Keeps server alive (prevents Render sleep)

2. **check_subs_dtl()** - Every 5 minutes
   - Checks and removes expired subscriptions

3. **remove_expired_subscriptions()** - Every hour
   - Cleanup expired subscription records

4. **subscription_renewal_reminder_task()** - Every 6 hours (optional)
   - Sends renewal reminders to users

5. **subscription_cleanup_task()** - Every hour (optional)
   - Additional cleanup task

6. **daily_stats_task()** - Daily at midnight (optional)
   - Sends statistics to admin

---

## 🧩 Extension Points

### Adding New Commands

Create new file in `plugins/`:

```python
# plugins/my_feature.py
from pyrogram import Client, filters

@Client.on_message(filters.command("mycommand"))
async def my_command(client: Client, message: Message):
    await message.reply_text("My feature!")
```

### Adding New Payment Methods

Extend `payment_utils.py`:

```python
async def create_custom_payment_link():
    # Your implementation
    pass
```

### Custom Background Tasks

Add to `scheduler.py`:

```python
async def my_custom_task():
    while True:
        await asyncio.sleep(3600)
        # Your task logic
```

---

## 📊 Monitoring & Logging

### Log Files

- **madxbotz.txt** - Main log file
  - Rotates at 50MB
  - Keeps 10 backup files
  - Logs all bot activity

### Log Levels

- `INFO` - Normal operations
- `WARNING` - Potential issues
- `ERROR` - Errors and exceptions

### Telegram Logging

- `LOG_CHAT` - Send important events to Telegram channel/group
- Bot restart notifications
- Error notifications (can be configured)

---

## 🔄 Update & Maintenance

### Updating Code

```bash
git pull origin main
pip install -r requirements.txt --upgrade
python main.py
```

### Database Migrations

MongoDB is schemaless, but for major changes:

1. Create migration script
2. Test on development database
3. Run on production with backup

### Backup Strategy

1. **Database**: Use MongoDB Atlas automated backups
2. **Configuration**: Keep `.env` backed up securely
3. **Code**: Use Git version control

---

## 🎯 Performance Optimization

### Bot Performance

- `TG_BOT_WORKERS` - Adjust based on load (default: 4)
- Use `async/await` throughout
- Database connection pooling (Motor handles this)

### Database Optimization

- Index on frequently queried fields
- MongoDB Atlas auto-scaling
- Query optimization

### Web Server

- aiohttp is async and performant
- Can handle multiple concurrent requests
- Consider load balancer for high traffic

---

This structure provides a solid foundation for a production-ready Telegram subscription bot with payment integration. The modular design makes it easy to extend and maintain.
