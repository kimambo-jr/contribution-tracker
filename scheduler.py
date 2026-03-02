from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from firebase_service import list_users, has_contributed_this_month
from notification_service import send_notification


def check_reminders():
    """Check all users and send reminders to those who haven't contributed this month."""
    now = datetime.utcnow()
    year = now.year
    month = now.month
    users = list_users()
    
    for u in users:
        email = u.get("email")
        phone = u.get("phone", "")
        method = u.get("notification_method", "email")
        
        # Check if user has contributed this month
        if not has_contributed_this_month(email):
            try:
                if method == "email":
                    send_notification(
                        contact=email,
                        method="email",
                        subject="Reminder: Monthly Contribution",
                        body=f"Hello,\n\nWe noticed you haven't recorded a contribution for {month}/{year}. "
                             f"Please log in and update your contribution.\n\nThank you."
                    )
                elif method == "sms" and phone:
                    send_notification(
                        contact=phone,
                        method="sms",
                        body=f"Reminder: Please submit your monthly contribution for {month}/{year}. Thank you!"
                    )
                elif method == "whatsapp" and phone:
                    send_notification(
                        contact=phone,
                        method="whatsapp",
                        body=f"Reminder: Please submit your monthly contribution for {month}/{year}. Thank you!"
                    )
            except Exception as e:
                print(f"Error sending reminder to {email}: {e}")


def start_scheduler():
    sched = BackgroundScheduler()
    # run daily at 1am UTC to check each day
    sched.add_job(check_reminders, "cron", hour=1)
    sched.start()
    return sched
