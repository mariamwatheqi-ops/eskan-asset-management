# I imported datetime to record when the alert was triggered
from datetime import datetime

# I imported my database object
from core.extensions import db


# This is my SecurityAlert model — it stores flagged suspicious activity
class SecurityAlert(db.Model):

    # I set the table name
    __tablename__ = "security_alerts"

    # This is the unique ID for each alert
    id = db.Column(db.Integer, primary_key=True)

    # This stores the type of alert — brute_force, rapid_updates, integrity_violation
    alert_type = db.Column(db.String(50), nullable=False)

    # This stores who triggered the alert — username or user ID
    actor = db.Column(db.String(120), nullable=True)

    # This stores a description of what happened
    description = db.Column(db.Text, nullable=False)

    # This stores the status — open, reviewed, or dismissed
    status = db.Column(db.String(20), default="open")

    # This stores when the alert was created
    triggered_at = db.Column(db.DateTime, default=datetime.utcnow)

    # This is what Python shows when I print a SecurityAlert object
    def __repr__(self):
        return f"<SecurityAlert {self.alert_type} | {self.actor} | {self.status}>"
