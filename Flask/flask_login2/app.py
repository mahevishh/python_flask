from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from models import db, User
from routes import main
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
app.register_blueprint(main)

# Create DB + Default Admin
with app.app_context():
    db.create_all()

    # Create default admin only if not exists
    if not User.query.filter_by(username="admin").first():
        admin = User(
            username="admin",
            password=generate_password_hash("admin123"),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Default admin created! username=admin, password=admin123")


if __name__ == "__main__":
    app.run(debug=True)
