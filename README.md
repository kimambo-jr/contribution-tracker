# Monthly Contribution Tracker with Multi-Channel Notifications

A Python web application built with Flask that keeps track of monthly contributions and sends reminders via **Email, SMS, or WhatsApp** to contributors. Data is stored in Firebase Firestore and scheduled checks dispatch reminders automatically.

## Features

✨ **Core Functionality:**
- Register users and track their monthly contribution amounts
- Record contributions by date
- View all contributors in an intuitive web interface
- Edit user notification preferences anytime

📢 **Multi-Channel Notifications:**
- 📧 **Email** reminders (via SMTP)
- 📱 **SMS** reminders (via Twilio)
- 💬 **WhatsApp** reminders (via Twilio)
- Automatic reminders sent to users who haven't contributed for the current month

## Requirements

- Python 3.9+
- Firebase account with Firestore enabled
- SMTP credentials (Gmail, SendGrid, etc.) for email
- Twilio account for SMS and WhatsApp notifications
  - [Sign up for Twilio](https://www.twilio.com/try-twilio)
  - Get your Account SID and Auth Token
  - Provision a phone number for SMS
  - Enable WhatsApp (Twilio provides a sandbox during trial)

## Setup

### 1. Clone/Copy the Repository
Copy the `contribution_app` folder to your machine.

### 2. Create a Python Virtual Environment
```sh
python -m venv venv
source venv/Scripts/activate   # Windows
# or `source venv/bin/activate` on macOS/Linux
```

### 3. Install Dependencies
```sh
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your credentials:

```env
FLASK_APP=app.py
FLASK_ENV=development
FLASK_SECRET=your_secret_key

# Firebase
GOOGLE_APPLICATION_CREDENTIALS="/path/to/serviceAccount.json"

# Email (SMTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_password  # Use app-specific password for Gmail

# Twilio (SMS & WhatsApp)
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890        # Your Twilio SMS number
TWILIO_WHATSAPP_NUMBER=+1234567890     # Your Twilio WhatsApp number
```

**Important Notes:**
- For **Gmail**: Generate an [App Password](https://support.google.com/accounts/answer/185833) instead of using your regular password
- For **Twilio**: Get credentials from your [Twilio Console](https://www.twilio.com/console)
- Phone numbers must include country code (e.g., `+12025551234`)

### 5. Run the Application
```sh
flask run
```

Visit `http://127.0.0.1:5000` in your browser.

## Usage

### Adding a User
1. Go to the **"Add New User"** section
2. Enter:
   - **Email**: For email notifications
   - **Monthly Amount**: The expected contribution
   - **Phone Number**: For SMS/WhatsApp (include country code)
   - **Notification Method**: Choose email, SMS, or WhatsApp
3. Click **"Add User"**

### Recording a Contribution
1. Go to the **"Record Contribution"** section
2. Enter the user's email and amount contributed
3. Click **"Record Contribution"**

### Editing Notification Preferences
1. In the **"Existing Users"** section, click the **"Edit"** button next to a user
2. Update their phone number or notification method
3. Click **"Save Changes"**

### Automatic Reminders
- The scheduler runs **daily at 1 AM UTC**
- It checks if each user has contributed during the current month
- If not, a reminder is sent via their chosen method:
  - **Email**: Full message with details
  - **SMS/WhatsApp**: Concise reminder to submit contribution

## Architecture

```
contribution_app/
├── app.py                       # Flask web application
├── firebase_service.py          # Firestore database operations
├── notification_service.py      # Email, SMS, and WhatsApp handling
├── scheduler.py                 # Background job for reminders
├── requirements.txt             # Python dependencies
├── .env.example                 # Configuration template
├── templates/
│   ├── index.html              # Main dashboard
│   └── edit_user.html          # User preferences editor
└── README.md
```

## Extending the Application

### Change Reminder Schedule
Edit `scheduler.py` and modify the cron expression:
```python
sched.add_job(check_reminders, "cron", hour=1)  # Current: 1 AM daily
```

### Use a Different Database
Replace `firebase_service.py` with SQLite, PostgreSQL, or MongoDB implementation.

### Deploy to Production
- Use a production WSGI server (Gunicorn, uWSGI)
- Deploy on Heroku, AWS, GCP, or Azure
- Use a cloud cron service (Cloud Scheduler, AWS EventBridge) for reliability

## Troubleshooting

**"Email configuration not set"**
- Ensure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USER`, `EMAIL_PASS` are in `.env`

**"Twilio configuration not set"**
- Ensure `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` are in `.env`

**SMS not sending**
- Verify phone number format includes country code (e.g., `+1234567890`)
- Check Twilio account has enough credits

**WhatsApp not working**
- Twilio WhatsApp is in sandbox mode by trial accounts; check the [Twilio WhatsApp Docs](https://www.twilio.com/docs/whatsapp)

---

**License:** MIT  
**Support:** For Twilio issues, visit [Twilio Docs](https://www.twilio.com/docs)
