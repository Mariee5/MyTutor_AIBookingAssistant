# Email Configuration Guide

## How Email Sending Works

The booking assistant sends confirmation emails after a booking is successfully created. Here's how it works:

### Email Flow

1. **Customer completes booking** → Booking is saved to database
2. **System attempts to send email** → Uses SMTP to send confirmation
3. **If email fails** → Booking is still saved, user sees a warning message

### Email Configuration Options

#### Option 1: Gmail (Recommended for Testing)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password:**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Enter "Booking Assistant" as the name
   - Copy the 16-character password

3. **Configure in `.streamlit/secrets.toml`:**
   ```toml
   SMTP_SERVER = "smtp.gmail.com"
   SMTP_PORT = "587"
   SMTP_EMAIL = "your_email@gmail.com"
   SMTP_PASSWORD = "your_16_char_app_password"
   ```

#### Option 2: Other Email Providers

**Outlook/Hotmail:**
```toml
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = "587"
SMTP_EMAIL = "your_email@outlook.com"
SMTP_PASSWORD = "your_password"
```

**Yahoo:**
```toml
SMTP_SERVER = "smtp.mail.yahoo.com"
SMTP_PORT = "587"
SMTP_EMAIL = "your_email@yahoo.com"
SMTP_PASSWORD = "your_app_password"
```

**Custom SMTP Server:**
```toml
SMTP_SERVER = "smtp.yourdomain.com"
SMTP_PORT = "587"  # or 465 for SSL
SMTP_EMAIL = "noreply@yourdomain.com"
SMTP_PASSWORD = "your_password"
```

### Option 3: No Email (Demo Mode)

If you don't configure email settings, the system will:
- ✅ Still save bookings to the database
- ✅ Show a message: "Email could not be sent, but booking was saved successfully"
- ✅ Work perfectly for testing/demo purposes

**To disable email (already default):**
- Simply don't set `SMTP_EMAIL` and `SMTP_PASSWORD`
- The system will gracefully handle this

### Email Content

The confirmation email includes:
- Customer name
- Booking ID
- Service type
- Date and time
- Status (confirmed)

### Testing Email

1. Make a test booking
2. Check if email arrives
3. If it fails, check:
   - SMTP credentials are correct
   - App password is used (for Gmail)
   - Firewall/antivirus isn't blocking SMTP
   - Port 587 is not blocked

### Troubleshooting

**"Email could not be sent" error:**
- Check SMTP credentials
- For Gmail, ensure you're using App Password, not regular password
- Check if port 587 is blocked by firewall
- Try port 465 with SSL (requires code modification)

**Email goes to spam:**
- This is normal for automated emails
- In production, use a professional email service (SendGrid, Mailgun, etc.)

**Connection timeout:**
- Check internet connection
- Verify SMTP server address
- Try different port (587 vs 465)

### Production Recommendations

For production deployment, consider:
1. **Email Service APIs** (more reliable):
   - SendGrid (free tier: 100 emails/day)
   - Mailgun (free tier: 5,000 emails/month)
   - AWS SES (very cheap)

2. **Update `app/tools.py`** to use API instead of SMTP:
   ```python
   # Example with SendGrid
   import sendgrid
   from sendgrid.helpers.mail import Mail
   
   sg = sendgrid.SendGridAPIClient(api_key=os.environ.get('SENDGRID_API_KEY'))
   message = Mail(
       from_email=SMTP_EMAIL,
       to_emails=to_email,
       subject=subject,
       plain_text_content=body
   )
   response = sg.send(message)
   ```

### Current Implementation

The current implementation uses Python's built-in `smtplib` which:
- ✅ Works with any SMTP server
- ✅ No additional API keys needed (just email credentials)
- ✅ Simple to configure
- ⚠️ May have deliverability issues
- ⚠️ Requires email account credentials

For a production system, consider upgrading to an email API service.

