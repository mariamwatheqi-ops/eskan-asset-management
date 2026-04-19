# I imported datetime so I can store when the user was created
from datetime import datetime

# I imported UserMixin so my User class works with Flask-Login automatically
from flask_login import UserMixin

# I imported my database and bcrypt objects from extensions
from core.extensions import db, bcrypt


# This is my User model — it maps to the "users" table in MySQL
class User(UserMixin, db.Model):

    # I tell SQLAlchemy the exact table name to use
    __tablename__ = "users"

    # This is the unique ID for each user — auto increments
    id = db.Column(db.Integer, primary_key=True)

    # This stores the username — must be unique, max 80 characters
    username = db.Column(db.String(80), unique=True, nullable=False)

    # This stores the email — must be unique
    email = db.Column(db.String(120), unique=True, nullable=False)

    # This stores the hashed password — never store plain text
    hashed_password = db.Column(db.String(255), nullable=False)

    # This stores the user role — admin, auditor, or viewer
    role = db.Column(db.String(20), nullable=False, default="viewer")

    # This stores when the account was created
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # This lets me deactivate a user without deleting them
    is_active = db.Column(db.Boolean, default=True)

    # This connects the user to their asset log entries
    asset_logs = db.relationship("AssetLog", backref="user", lazy=True)

    # This connects the user to their login log entries
    login_logs = db.relationship("LoginLog", backref="user", lazy=True)

    # This method hashes the password and saves it — I never store plain text
    def set_password(self, password):
        self.hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

    # This method checks if a given password matches the stored hash
    def check_password(self, password):
        return bcrypt.check_password_hash(self.hashed_password, password)

    # This returns True if the user is an admin
    def is_admin(self):
        return self.role == "admin"

    # This returns True if the user is an admin or auditor
    def is_auditor(self):
        return self.role in ("admin", "auditor")

    # This is what Python shows when I print a User object
    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
