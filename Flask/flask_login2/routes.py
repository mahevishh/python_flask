from flask import render_template, request, redirect, session, Blueprint, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

main = Blueprint("main", __name__)

# Home
@main.route("/")
def home():
    return render_template("index.html", title="Home")


# Register
@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # ❗ CHECK IF USERNAME ALREADY EXISTS
        existing = User.query.filter_by(username=username).first()
        if existing:
            return render_template("register.html", error="Username already exists!")

        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("main.login"))

    return render_template("register.html")


# Login
@main.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["is_admin"] = user.is_admin
            user.logged_in = True
            db.session.commit()

            if user.is_admin:
                return redirect("/admin")
            else:
                return redirect("/dashboard")
        else:
            error = "Invalid credentials"

    return render_template("login.html", error=error, title="Login")


# Logout
@main.route("/logout")
def logout():
    if "user_id" in session:
        user = User.query.get(session["user_id"])
        user.logged_in = False
        db.session.commit()

    session.clear()
    return redirect(url_for("main.login"))

# User dashboard
@main.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("main.login"))
    return render_template("dashboard.html")

# Admin Dashboard
@main.route("/admin")
def admin_dashboard():
    if "user_id" not in session:
        return redirect(url_for("main.login"))

    user = User.query.get(session["user_id"])
    if not user.is_admin:
        return "Unauthorized Access"

    all_users = User.query.all()
    return render_template("admin_dashboard.html", users=all_users)
