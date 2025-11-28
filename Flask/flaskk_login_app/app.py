from flask import Flask, request, render_template_string, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Database config
DB_NAME = "users.db"
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_NAME}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# -------------------- User Model --------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    logged_in = db.Column(db.Boolean, default=False)  # Track login status

# -------------------- Ensure Column Exists --------------------
def ensure_logged_in_column():
    if not os.path.exists(DB_NAME):
        return  # DB will be created later

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(user)")
    columns = [col[1] for col in cursor.fetchall()]
    if "logged_in" not in columns:
        cursor.execute("ALTER TABLE user ADD COLUMN logged_in BOOLEAN DEFAULT 0")
        conn.commit()
    conn.close()

ensure_logged_in_column()
with app.app_context():
    db.create_all()

# -------------------- Home Page --------------------
home_html = """
<h1>Welcome!</h1>
{% if users_exist %}
    <a href="{{ url_for('login') }}"><button>Login</button></a>
{% else %}
    <a href="{{ url_for('register') }}"><button>Register</button></a>
{% endif %}
"""

@app.route("/")
def home():
    users_exist = User.query.first() is not None
    return render_template_string(home_html, users_exist=users_exist)

# -------------------- Register Page --------------------
register_html = """
<h2>Register</h2>
<form method="POST">
    <label>Username:</label>
    <input type="text" name="username" required><br><br>

    <label>Password:</label>
    <input type="password" name="password" required><br><br>

    <button type="submit">Register</button>
</form>
"""

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if User.query.filter_by(username=username).first():
            return "Username already exists!"

        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256', salt_length=8)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template_string(register_html)

# -------------------- Login Page --------------------
login_html = """
<h2>Login</h2>
<form method="POST">
    <label>Username:</label>
    <input type="text" name="username" required><br><br>

    <label>Password:</label>
    <input type="password" name="password" required><br><br>

    <button type="submit">Login</button>
</form>
"""

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()
        if not user:
            return "User not found!"

        if check_password_hash(user.password, password):
            session['user'] = username
            user.logged_in = True
            db.session.commit()
            return redirect(url_for("dashboard"))
        else:
            return "Incorrect password!"

    return render_template_string(login_html)

# -------------------- Dashboard --------------------
@app.route("/dashboard")
def dashboard():
    if 'user' in session:
        return f"""
        Hello, {session['user']}! Welcome to your dashboard.<br>
        <a href='/logout'>Logout</a><br>
        <a href='/active_users'>See Active Users</a>
        """
    else:
        return redirect(url_for("login"))

# -------------------- Logout --------------------
@app.route("/logout")
def logout():
    if 'user' in session:
        user = User.query.filter_by(username=session['user']).first()
        if user:
            user.logged_in = False
            db.session.commit()
        session.pop('user', None)
    return redirect(url_for("login"))

# -------------------- Active Users --------------------
@app.route("/active_users")
def active_users():
    users = User.query.filter_by(logged_in=True).all()
    output = [u.username for u in users]
    return f"Active Users: {output}"

# -------------------- Run App --------------------
if __name__ == "__main__":
    app.run(debug=True)
