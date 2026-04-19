# I imported datetime to record when each log entry was created
from datetime import datetime

# I imported my database object
from core.extensions import db


# This is my AssetLog model — it maps to the "asset_logs" table
# I use this to record every action done to an asset
class AssetLog(db.Model):

    # I set the table name
    __tablename__ = "asset_logs"

    # This is the unique ID for each log entry
    id = db.Column(db.Integer, primary_key=True)

    # This links the log to the user who did the action
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # This links the log to the asset that was affected
    asset_id = db.Column(db.Integer, db.ForeignKey("assets.id"), nullable=True)

    # This stores what happened — create, update, delete, or view
    action = db.Column(db.String(20), nullable=False)

    # This stores extra details about what changed
    detail = db.Column(db.Text, nullable=True)

    # This records when the action happened
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # This is what Python shows when I print an AssetLog object
    def __repr__(self):
        return f"<AssetLog user={self.user_id} asset={self.asset_id} action={self.action}>"


# This is my LoginLog model — it maps to the "login_logs" table
# I use this to record every login attempt, successful or not
class LoginLog(db.Model):

    # I set the table name
    __tablename__ = "login_logs"

    # This is the unique ID for each login log entry
    id = db.Column(db.Integer, primary_key=True)

    # This links to the user — it can be empty if the username doesn't exist
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    # This stores whatever username was typed — even if it doesn't exist
    username_attempted = db.Column(db.String(80), nullable=True)

    # This stores whether the login worked — "success" or "failure"
    result = db.Column(db.String(10), nullable=False)

    # This stores the IP address of the person who tried to log in
    ip_address = db.Column(db.String(45), nullable=True)

    # This records when the login attempt happened
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # This is what Python shows when I print a LoginLog object
    def __repr__(self):
        return f"<LoginLog user={self.username_attempted} result={self.result}>"
