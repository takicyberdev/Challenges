import os
import secrets
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash

import db

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5000")
FLAG = os.environ.get("FLAG", f"TAKI{{buy_me_a_sowrd_{secrets.token_hex(4)}}}")


# ---------------------------------------------------------------------------
# Helpers / decorators
# ---------------------------------------------------------------------------

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Log in to continue.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Log in to continue.")
            return redirect(url_for("login"))
        user = db.find_user_by_id(session["user_id"])
        if not user or not user["is_admin"]:
            return render_template("403.html"), 403
        return view(*args, **kwargs)
    return wrapped


def current_user():
    if "user_id" not in session:
        return None
    return db.find_user_by_id(session["user_id"])


# ---------------------------------------------------------------------------
# Store pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    swords = db.get_all_swords()
    return render_template("index.html", swords=swords, user=current_user())


@app.route("/sword/<int:sword_id>")
def sword_detail(sword_id):
    sword = db.get_sword(sword_id)
    if sword is None:
        return render_template("404.html"), 404
    return render_template("sword.html", sword=sword, user=current_user())


@app.route("/contact")
def contact():
    # admin_email is only ever rendered inside an HTML comment in the template —
    # never as visible page text.
    return render_template(
        "contact.html", admin_email=db.ADMIN_EMAIL, user=current_user()
    )


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = db.find_user_by_email(email)
        if user and user["password_hash"] == db.hash_password(password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Logged in.")
            return redirect(url_for("index"))
        flash("Invalid email or password.")
    return render_template("login.html", user=current_user())


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Password reset 
# ---------------------------------------------------------------------------

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
    
        email = [e.strip().lower() for e in request.form.getlist("email") if e.strip()]

        if not email:
            flash("Enter an email address.")
            return render_template("forgot_password.html", user=current_user())

        # BUG: the account is looked up using only the first address...
        user = db.find_user_by_email(email[0])

        if user:
            token = db.create_reset_token(user["id"])
            reset_link = f"{BASE_URL}{url_for('reset_password', token=token)}"

            # ...but the reset link is mailed to every address submitted.
            for address in email:
                db.send_mail(
                    recipient=address,
                    subject="Reset your Taki Cyber Sword Store password",
                    body=(
                        f"We received a request to reset the password for "
                        f"{user['email']}.<br><br>"
                        f'Reset it here: <a href="{reset_link}">{reset_link}</a><br><br>'
                        f"This link expires in 15 minutes. If you didn't "
                        f"request this, ignore this email."
                    ),
                )


        flash("If that account exists, a reset link has been sent.")
        return redirect(url_for("forgot_password"))

    return render_template("forgot_password.html", user=current_user())


@app.route("/reset/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_row = db.get_valid_reset_token(token)
    if token_row is None:
        return render_template("reset_invalid.html"), 400

    if request.method == "POST":
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm") or ""
        if len(password) < 4:
            flash("Password must be at least 4 characters.")
            return render_template("reset_password.html", token=token)
        if password != confirm:
            flash("Passwords do not match.")
            return render_template("reset_password.html", token=token)

        db.update_password(token_row["user_id"], password)
        db.consume_reset_token(token_row["id"])
        flash("Password updated. You can log in now.")
        return redirect(url_for("login"))

    return render_template("reset_password.html", token=token)


# ---------------------------------------------------------------------------
# Mailbox 
# ---------------------------------------------------------------------------

@app.route("/mailbox")
def mailbox():
    mails = db.get_mails_for(db.PLAYER_EMAIL)
    return render_template(
        "mailbox.html", mails=mails, player_email=db.PLAYER_EMAIL, user=current_user()
    )


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------

@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html", flag=FLAG, user=current_user())


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    db.init_db(FLAG)
    print(f" * Player credentials: {db.PLAYER_EMAIL} / {db.PLAYER_PASSWORD}")
  
    app.run(host="0.0.0.0", port=5000, debug=False)
