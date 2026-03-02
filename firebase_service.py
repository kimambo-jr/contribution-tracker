import os
import firebase_admin
from firebase_admin import credentials, firestore, initialize_app
from datetime import datetime, timedelta


def init_firebase():
    # Expect GOOGLE_APPLICATION_CREDENTIALS env to be set to service account JSON
    cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not firebase_admin._apps:
        if not cred_path or not os.path.isfile(cred_path):
            # missing credentials; return a stub client for testing
            print("[firebase_service] Warning: no valid credentials found, using mock client")
            class _StubCollection:
                def __init__(self):
                    self._data = []
                def stream(self):
                    return []
                def add(self, data):
                    self._data.append(data)
                def document(self, key):
                    class _Doc:
                        def __init__(self, dct):
                            self._dct = dct
                        def set(self, d):
                            pass
                        def update(self, d):
                            pass
                        def get(self):
                            class R:
                                exists = False
                                def to_dict(self):
                                    return {}
                            return R()
                    return _Doc({})
            class _StubClient:
                def collection(self, name):
                    return _StubCollection()
            return _StubClient()
        cred = credentials.Certificate(cred_path)
        initialize_app(cred)

    return firestore.client()


def get_db():
    return init_firebase()


def add_user(email: str, monthly_amount: float, phone: str = "", notification_method: str = "email"):
    """
    Add a user with contact info and notification preference.
    
    Args:
        email: User's email address
        monthly_amount: Monthly contribution amount
        phone: Phone number (for SMS/WhatsApp, include country code e.g. +1234567890)
        notification_method: 'email', 'sms', or 'whatsapp'
    """
    db = get_db()
    users = db.collection("users")
    
    # Validate notification method
    if notification_method not in ["email", "sms", "whatsapp"]:
        raise ValueError("notification_method must be 'email', 'sms', or 'whatsapp'")
    
    users.document(email).set({
        "email": email,
        "monthly_amount": monthly_amount,
        "phone": phone,
        "notification_method": notification_method,
        "created_at": firestore.SERVER_TIMESTAMP,
    })


def update_user_notification(email: str, phone: str = None, notification_method: str = None):
    """Update a user's notification preferences."""
    db = get_db()
    users = db.collection("users")
    update_data = {}
    
    if phone is not None:
        update_data["phone"] = phone
    if notification_method is not None:
        if notification_method not in ["email", "sms", "whatsapp"]:
            raise ValueError("notification_method must be 'email', 'sms', or 'whatsapp'")
        update_data["notification_method"] = notification_method
    
    if update_data:
        users.document(email).update(update_data)


def record_contribution(email: str, amount: float, date=None):
    db = get_db()
    contribs = db.collection("contributions")
    data = {
        "email": email,
        "amount": amount,
        "timestamp": date if date else firestore.SERVER_TIMESTAMP,
    }
    contribs.add(data)


def list_users():
    db = get_db()
    users = db.collection("users").stream()
    return [u.to_dict() for u in users]


def get_user(email: str):
    """Get a specific user's details."""
    db = get_db()
    doc = db.collection("users").document(email).get()
    if doc.exists:
        return doc.to_dict()
    return None


def contributions_for_month(email: str, year: int, month: int):
    db = get_db()
    contribs = db.collection("contributions")
    # compute first and last day of the month using datetime
    start = datetime(year, month, 1)
    # move to first day of next month then subtract a second
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    end = next_month - timedelta(seconds=1)
    query = (
        contribs
        .where("email", "==", email)
        .where("timestamp", ">=", start)
        .where("timestamp", "<=", end)
    )
    return [c.to_dict() for c in query.stream()]


def has_contributed_this_month(email: str) -> bool:
    """Check if user has contributed in current month."""
    now = datetime.utcnow()
    contribs = contributions_for_month(email, now.year, now.month)
    return len(contribs) > 0
