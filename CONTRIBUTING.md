# 🤝 Contributing Guide

Thank you for considering contributing to the Telegram Subscription Bot! This guide will help you get started.

---

## 📋 Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Setup](#development-setup)
4. [Project Structure](#project-structure)
5. [Coding Standards](#coding-standards)
6. [Submitting Changes](#submitting-changes)
7. [Reporting Issues](#reporting-issues)
8. [Feature Requests](#feature-requests)

---

## 📜 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for everyone. Please be respectful and constructive in your interactions.

### Our Standards

- ✅ Be respectful and inclusive
- ✅ Provide constructive feedback
- ✅ Focus on what's best for the community
- ✅ Show empathy towards others

---

## 🚀 Getting Started

### Prerequisites

- Python 3.12 or higher
- Git
- MongoDB (local or Atlas)
- Basic knowledge of Python and Telegram bots

### Areas to Contribute

- 🐛 **Bug Fixes** - Fix existing issues
- ✨ **New Features** - Add new functionality
- 📚 **Documentation** - Improve docs
- 🎨 **UI/UX** - Enhance user experience
- 🧪 **Testing** - Add tests
- 🔧 **Optimization** - Improve performance

---

## 💻 Development Setup

### 1. Fork the Repository

Click the "Fork" button on GitHub to create your copy.

### 2. Clone Your Fork

```bash
git clone https://github.com/YOUR_USERNAME/telegram-subscription-bot.git
cd telegram-subscription-bot
```

### 3. Add Upstream Remote

```bash
git remote add upstream https://github.com/ORIGINAL_OWNER/telegram-subscription-bot.git
```

### 4. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bugfix-name
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment

```bash
cp .env.example .env
# Edit .env with your test credentials
```

### 7. Run the Bot

```bash
python main.py
```

---

## 📁 Project Structure

```
telegram-subscription-bot/
├── main.py                 # Entry point
├── bot.py                  # Main bot class
├── config.py               # Configuration
├── helper_func.py          # Utilities
├── payment_utils.py        # Payment utilities
├── scheduler.py            # Background tasks
├── database/
│   └── database.py         # Database models
└── plugins/
    ├── start.py            # Start commands
    ├── subscription.py     # Subscriptions
    ├── admin.py            # Admin commands
    ├── web_server.py       # Webhooks
    └── funct_manage.py     # Management
```

### Key Files

- **Plugins**: Add new handlers in `plugins/`
- **Database**: Modify models in `database/database.py`
- **Config**: Update settings in `config.py`
- **Utils**: Add utilities in respective files

---

## 📐 Coding Standards

### Python Style Guide

Follow **PEP 8** style guide:

```python
# Good
def calculate_expiry_time(duration: str) -> int:
    """Calculate subscription expiry timestamp."""
    duration_map = {
        "1month": 2592000,
        "1year": 31536000
    }
    return duration_map.get(duration, 0)


# Bad
def calc_exp(d):
    m={"1month":2592000,"1year":31536000}
    return m.get(d,0)
```

### Code Formatting

- **Indentation**: 4 spaces (no tabs)
- **Line Length**: Max 100 characters
- **Imports**: Organize imports
  ```python
  # Standard library
  import os
  import time
  
  # Third-party
  from pyrogram import Client, filters
  
  # Local
  from config import ADMINS
  from database.database import add_user
  ```

### Naming Conventions

- **Functions**: `snake_case`
  ```python
  def get_user_subscriptions():
      pass
  ```

- **Classes**: `PascalCase`
  ```python
  class SubscriptionManager:
      pass
  ```

- **Constants**: `UPPER_SNAKE_CASE`
  ```python
  MAX_RETRIES = 3
  DEFAULT_TIMEOUT = 30
  ```

- **Private Functions**: Prefix with `_`
  ```python
  def _internal_helper():
      pass
  ```

### Type Hints

Use type hints for better code clarity:

```python
def create_payment_link(amount: float, description: str) -> dict:
    """Create a payment link."""
    return {"url": "...", "id": "..."}
```

### Docstrings

Add docstrings to all functions:

```python
def add_subscription(user_id: int, service_id: str, expiry: float) -> str:
    """
    Add a new subscription for a user.
    
    Args:
        user_id: Telegram user ID
        service_id: MongoDB ObjectId of the service
        expiry: Unix timestamp of expiry date
    
    Returns:
        Subscription ID (ObjectId as string)
    
    Raises:
        ValueError: If parameters are invalid
    """
    # Implementation
    pass
```

### Error Handling

Always use proper error handling:

```python
# Good
try:
    result = await dangerous_operation()
except SpecificError as e:
    LOGGER(__name__).error(f"Error: {str(e)}")
    await message.reply_text("An error occurred. Please try again.")
    return

# Bad
try:
    result = dangerous_operation()
except:
    pass
```

### Async/Await

Use async/await for I/O operations:

```python
# Good
async def fetch_user_data(user_id: int):
    user = await Users.find_one({"_id": user_id})
    return user

# Bad
def fetch_user_data(user_id: int):
    user = Users.find_one({"_id": user_id})  # Blocking!
    return user
```

---

## 🔧 Adding New Features

### Adding a New Command

1. **Create handler in plugins**

```python
# plugins/my_feature.py
from pyrogram import Client, filters
from pyrogram.types import Message

@Client.on_message(filters.command("mycommand") & filters.private)
async def my_command_handler(client: Client, message: Message):
    """Handle /mycommand command."""
    await message.reply_text("Hello from my command!")
```

2. **Add to documentation**

Update `README.md` and `FEATURES.md` with the new command.

### Adding a New Database Model

1. **Define model in database.py**

```python
# database/database.py
@instance.register
class MyModel(Document):
    field1 = fields.StrField(required=True)
    field2 = fields.IntField(default=0)
    
    class Meta:
        collection_name = "my_collection"
```

2. **Add CRUD operations**

```python
async def add_my_model(field1: str, field2: int):
    model = MyModel(field1=field1, field2=field2)
    await model.commit()
    return model.pk
```

### Adding a Background Task

1. **Create task in scheduler.py**

```python
# scheduler.py
async def my_background_task():
    """My custom background task."""
    while True:
        await asyncio.sleep(3600)  # Run every hour
        
        try:
            # Your task logic
            pass
        except Exception as e:
            LOGGER(__name__).error(f"Error in task: {str(e)}")
```

2. **Register in bot.py**

```python
# bot.py
from scheduler import my_background_task

# In Bot.start() method
asyncio.create_task(my_background_task())
```

---

## 🧪 Testing

### Manual Testing

1. **Test locally** with test credentials
2. **Verify all commands** work correctly
3. **Test payment flow** with test cards
4. **Check error handling**

### Test Checklist

- [ ] All commands work
- [ ] Payment flow completes
- [ ] Database operations succeed
- [ ] Error messages are user-friendly
- [ ] No console errors
- [ ] Webhook receives payments
- [ ] Background tasks run

---

## 📝 Submitting Changes

### 1. Commit Your Changes

```bash
git add .
git commit -m "feat: Add new feature"
# or
git commit -m "fix: Fix bug in payment handler"
```

**Commit Message Format:**

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation
- `style:` - Formatting
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance

### 2. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 3. Create Pull Request

1. Go to your fork on GitHub
2. Click "New Pull Request"
3. Fill in the PR template:
   - **Title**: Clear, descriptive title
   - **Description**: What changed and why
   - **Testing**: How you tested
   - **Screenshots**: If UI changes

### 4. Wait for Review

- Maintainers will review your PR
- Make requested changes if needed
- Once approved, it will be merged!

---

## 🐛 Reporting Issues

### Before Reporting

1. **Search existing issues** - Maybe it's already reported
2. **Test with latest code** - Update to latest version
3. **Collect information** - Logs, screenshots, steps to reproduce

### Creating an Issue

Use the issue template:

**Title**: Clear, descriptive title

**Description**:
```
## Description
Brief description of the issue

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- Python version: 3.12
- OS: Ubuntu 22.04
- Deployment: Render.com

## Logs
```
Paste relevant logs here
```

## Screenshots
If applicable
```

---

## 💡 Feature Requests

### Suggesting Features

1. **Check existing requests** - Maybe it's already requested
2. **Be specific** - Clearly describe the feature
3. **Explain use case** - Why is it needed?
4. **Consider alternatives** - Are there other solutions?

### Feature Request Template

```
## Feature Description
What feature do you want?

## Use Case
Why do you need this feature?

## Proposed Solution
How should it work?

## Alternatives Considered
What other solutions exist?

## Additional Context
Any other information
```

---

## 🎯 Priority Areas

We especially welcome contributions in:

1. **Payment Gateways**
   - Add Stripe integration
   - Add PayPal integration
   - Add cryptocurrency support

2. **Features**
   - Referral system
   - Discount codes
   - Trial periods
   - Email notifications

3. **Admin Panel**
   - Web-based admin panel
   - Advanced analytics
   - Revenue reports

4. **Testing**
   - Unit tests
   - Integration tests
   - Load testing

5. **Documentation**
   - Video tutorials
   - More examples
   - Translations

---

## 📚 Resources

### Documentation
- [README.md](README.md) - Main documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) - Architecture

### External Resources
- [Pyrogram Documentation](https://docs.pyrogram.org)
- [MongoDB Motor](https://motor.readthedocs.io)
- [Razorpay API](https://razorpay.com/docs/api)
- [aiohttp Docs](https://docs.aiohttp.org)

---

## 🏆 Recognition

Contributors will be:
- Listed in README.md
- Credited in release notes
- Mentioned on social media (with permission)

---

## ❓ Questions?

- **General Questions**: Open a discussion
- **Bug Reports**: Create an issue
- **Security Issues**: Email privately (don't create public issue)
- **Feature Requests**: Create an issue with [Feature Request] tag

---

## 📄 License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

**Thank you for contributing! 🎉**

Every contribution, no matter how small, makes a difference!
