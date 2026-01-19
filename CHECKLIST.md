# ✅ Deployment Checklist

Use this checklist to ensure everything is configured correctly before going live.

---

## 📋 Pre-Deployment Checklist

### 1. Environment Configuration

- [ ] **TG_BOT_TOKEN** - Valid bot token from @BotFather
- [ ] **APP_ID** - Telegram API ID from my.telegram.org
- [ ] **API_HASH** - Telegram API Hash from my.telegram.org
- [ ] **OWNER_ID** - Your Telegram user ID
- [ ] **DATABASE_URL** - MongoDB Atlas connection string
- [ ] **DATABASE_NAME** - Database name (default: subsmanage)
- [ ] **RAZORPAY_KEY_ID** - Razorpay Key ID (Test or Live)
- [ ] **RAZORPAY_SECRET_KEY** - Razorpay Secret Key
- [ ] **BASE_URL** - Your deployment URL with trailing slash
- [ ] **ADMINS** - Space-separated admin user IDs
- [ ] **LOG_CHAT** - Log channel/group ID

### 2. Database Setup

- [ ] MongoDB Atlas account created
- [ ] Cluster created (Free tier M0 is fine)
- [ ] Database user created with read/write permissions
- [ ] IP whitelist configured (0.0.0.0/0 for cloud platforms)
- [ ] Connection string tested and working
- [ ] Database name matches environment variable

### 3. Razorpay Configuration

- [ ] Razorpay account created
- [ ] KYC verification completed (for Live mode)
- [ ] API keys generated (Test for testing, Live for production)
- [ ] Keys added to environment variables
- [ ] Test payment completed successfully

### 4. Telegram Bot Setup

- [ ] Bot created via @BotFather
- [ ] Bot username is memorable and available
- [ ] Bot profile photo uploaded
- [ ] Bot description set
- [ ] Bot commands set in BotFather:
  ```
  start - Start the bot
  help - Show help information
  buyservice - Browse and purchase services
  mysub - Check active subscriptions
  plans - View all available plans
  ```

### 5. Telegram Groups

- [ ] All service groups created
- [ ] Bot added to all groups
- [ ] Bot promoted to admin in all groups
- [ ] Bot has "Invite users via link" permission
- [ ] Group IDs collected (use @userinfobot)

### 6. Log Channel

- [ ] Private channel created for logs
- [ ] Bot added as admin to log channel
- [ ] Channel ID collected
- [ ] Test message sent successfully

---

## 🚀 Deployment Checklist

### 1. Code Preparation

- [ ] All files are in the repository
- [ ] .gitignore properly configured
- [ ] No sensitive data in code
- [ ] requirements.txt is complete
- [ ] Code compiles without errors

### 2. Platform Setup (Render.com Example)

- [ ] Render account created
- [ ] GitHub repository connected
- [ ] Web Service created
- [ ] Build command set: `pip install -r requirements.txt`
- [ ] Start command set: `python main.py`
- [ ] All environment variables added
- [ ] Service deployed successfully

### 3. Post-Deployment

- [ ] Service is running (check logs)
- [ ] BASE_URL updated with actual deployment URL
- [ ] Service redeployed after BASE_URL update
- [ ] Web server accessible (visit https://your-app.com/)
- [ ] Bot responds to /start in Telegram

---

## 🔗 Webhook Configuration

### Razorpay Webhook

- [ ] Login to Razorpay Dashboard
- [ ] Navigate to Settings → Webhooks
- [ ] Create new webhook
- [ ] Webhook URL: `https://your-app.com/payment-success`
- [ ] Events selected: `payment.captured`, `payment_link.paid`
- [ ] Webhook is Active
- [ ] Webhook secret saved (if using signature verification)

### Test Webhook

- [ ] Create test service via /addservice
- [ ] Make test payment
- [ ] Check Render logs for webhook received
- [ ] Subscription added to database
- [ ] User can access /mysub with invite link

---

## 🧪 Testing Checklist

### User Flow Testing

- [ ] **/start** - Welcome message displays
- [ ] **Help Menu** - Help information shows correctly
- [ ] **/buyservice** - Services list displays
- [ ] **Service Selection** - Service details show with plans
- [ ] **Plan Selection** - Payment link generated
- [ ] **Payment** - Razorpay page opens correctly
- [ ] **Payment Complete** - Webhook receives confirmation
- [ ] **/mysub** - Subscription shows with invite link
- [ ] **Group Access** - Invite link works
- [ ] **/plans** - All plans display correctly

### Payment Testing (Test Mode)

- [ ] **Test Card Payment**
  - Card: 4111 1111 1111 1111
  - CVV: 123
  - Expiry: Any future date
  - OTP: 1234
- [ ] **Test UPI Payment**
  - UPI ID: success@razorpay
- [ ] Payment success webhook received
- [ ] Subscription created in database
- [ ] User receives access

### Admin Commands Testing

- [ ] **/addservice** - Can add new service
- [ ] **/broadcast** - Message sent to all users
- [ ] **/stats** - Statistics display correctly
- [ ] **/addsub** - Manual subscription added
- [ ] **/delsub** - Subscription removed

### Background Tasks Testing

- [ ] Server ping running (check logs every 2 min)
- [ ] Subscription checker running (check logs every 5 min)
- [ ] Expired subscriptions removed
- [ ] Users removed from groups on expiry
- [ ] Expiry notifications sent

### Error Handling Testing

- [ ] Invalid commands show help
- [ ] Payment failures handled gracefully
- [ ] Database errors logged
- [ ] User-friendly error messages
- [ ] No crashes on errors

---

## 🔒 Security Checklist

### Credentials

- [ ] .env file NOT committed to Git
- [ ] Razorpay keys are secure
- [ ] MongoDB password is strong
- [ ] Bot token kept confidential
- [ ] Admin IDs correct and secure

### Permissions

- [ ] Only admins can access admin commands
- [ ] Bot has minimum required permissions in groups
- [ ] Database user has minimum required permissions
- [ ] API keys have appropriate scopes

### HTTPS

- [ ] All URLs use HTTPS (not HTTP)
- [ ] Webhook URL is HTTPS
- [ ] BASE_URL is HTTPS
- [ ] Payment links are HTTPS

---

## 📊 Monitoring Checklist

### Logging

- [ ] Logs are being generated
- [ ] Log file rotation working
- [ ] Important events logged
- [ ] Errors logged with details
- [ ] Log channel receiving messages

### Database

- [ ] Users being added on /start
- [ ] Services stored correctly
- [ ] Subscriptions tracked properly
- [ ] Temp payments cleaned up
- [ ] Database size monitored

### Payments

- [ ] All payments tracked
- [ ] Payment IDs stored
- [ ] Failed payments logged
- [ ] Webhook delivery monitored in Razorpay

### Performance

- [ ] Bot response time acceptable
- [ ] Database queries fast
- [ ] Web server responsive
- [ ] No memory leaks
- [ ] CPU usage normal

---

## 🎯 Go-Live Checklist

### Final Steps Before Production

- [ ] All testing completed successfully
- [ ] No critical bugs found
- [ ] Documentation reviewed
- [ ] Admin trained on bot usage
- [ ] Support plan in place

### Switch to Live Mode

- [ ] Complete Razorpay KYC verification
- [ ] Generate Live API keys in Razorpay
- [ ] Update RAZORPAY_KEY_ID in environment
- [ ] Update RAZORPAY_SECRET_KEY in environment
- [ ] Redeploy service
- [ ] Create new webhook with Live mode URL
- [ ] Test with small real payment

### Launch

- [ ] Make first real payment to verify
- [ ] Monitor for first few transactions
- [ ] Check all subscriptions activate correctly
- [ ] Verify group access works
- [ ] Announce to users
- [ ] Monitor logs for errors

---

## 📞 Post-Launch Monitoring

### Daily Tasks

- [ ] Check error logs
- [ ] Verify payments processing
- [ ] Monitor subscription activations
- [ ] Check database health
- [ ] Review user feedback

### Weekly Tasks

- [ ] Review statistics
- [ ] Check expired subscriptions
- [ ] Verify webhook reliability
- [ ] Update documentation if needed
- [ ] Plan improvements

### Monthly Tasks

- [ ] Analyze revenue
- [ ] Review user growth
- [ ] Check service performance
- [ ] Update pricing if needed
- [ ] Plan new features

---

## 🆘 Emergency Contacts

### Critical Issues

If critical issues arise:

1. **Bot Down**
   - Check Render service status
   - Review deployment logs
   - Verify environment variables
   - Restart service if needed

2. **Payment Issues**
   - Check Razorpay dashboard
   - Verify webhook status
   - Review webhook logs
   - Contact Razorpay support if needed

3. **Database Issues**
   - Check MongoDB Atlas status
   - Verify connection string
   - Check IP whitelist
   - Review database logs

### Support Resources

- **Render Support**: https://render.com/docs
- **Razorpay Support**: https://razorpay.com/support
- **MongoDB Support**: https://support.mongodb.com
- **Telegram Bot API**: https://core.telegram.org/bots

---

## ✅ Completion

When all items are checked:

- [ ] **Everything is configured correctly**
- [ ] **All tests pass**
- [ ] **Bot is live and working**
- [ ] **Monitoring is in place**
- [ ] **Ready for users!**

---

**Congratulations! Your bot is ready for production! 🎉**

Keep this checklist for future reference and re-verify periodically.
