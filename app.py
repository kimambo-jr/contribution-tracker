from flask import Flask, render_template, request, redirect, url_for, flash
from firebase_service import add_user, record_contribution, list_users, get_user, update_user_notification
from scheduler import start_scheduler
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "devkey")

# start background scheduler when app starts
sched = start_scheduler()


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        email = request.form.get("email")
        amount = request.form.get("amount")
        phone = request.form.get("phone", "")
        notification_method = request.form.get("notification_method", "email")
        
        try:
            add_user(email, float(amount), phone, notification_method)
            flash(f"User {email} added with {notification_method} notifications", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("index"))

    users = list_users()
    return render_template("index.html", users=users)


@app.route("/contribute", methods=["POST"])
def contribute():
    email = request.form.get("email")
    amount = request.form.get("amount")
    try:
        record_contribution(email, float(amount))
        flash("Contribution recorded", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")
    return redirect(url_for("index"))


@app.route("/edit/<email>", methods=["GET", "POST"])
def edit_user(email):
    if request.method == "POST":
        phone = request.form.get("phone", "")
        notification_method = request.form.get("notification_method", "email")
        try:
            update_user_notification(email, phone, notification_method)
            flash(f"User {email} updated", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("index"))
    
    user = get_user(email)
    if not user:
        flash(f"User {email} not found", "danger")
        return redirect(url_for("index"))
    
    return render_template("edit_user.html", user=user)


if __name__ == "__main__":
    app.run(debug=True)
