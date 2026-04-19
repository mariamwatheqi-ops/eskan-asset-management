# I imported datetime and timedelta so I can check events within a time window
from datetime import datetime, timedelta

# I imported my database object
from core.extensions import db

# I set how many failed logins trigger a brute force alert
FAILED_LOGIN_THRESHOLD = 5

# I set the time window to check for failed logins (in minutes)
FAILED_LOGIN_WINDOW = 10

# I set how many rapid asset updates trigger an alert
RAPID_UPDATE_THRESHOLD = 10

# I set the time window to check for rapid updates (in minutes)
RAPID_UPDATE_WINDOW = 5


# This function checks if someone is brute forcing the login page
def check_brute_force(username, ip_address):

    # I import here to avoid circular imports
    from core.models.log import LoginLog
    from core.models.security_alert import SecurityAlert

    # I calculate the start of my time window
    window_start = datetime.utcnow() - timedelta(minutes=FAILED_LOGIN_WINDOW)

    # I count how many failed logins happened for this username in the time window
    failure_count = LoginLog.query.filter(
        LoginLog.username_attempted == username,
        LoginLog.result == "failure",
        LoginLog.timestamp >= window_start
    ).count()

    # If there are too many failures, I create an alert
    if failure_count >= FAILED_LOGIN_THRESHOLD:

        # I check if an alert for this user already exists so I don't duplicate it
        existing = SecurityAlert.query.filter(
            SecurityAlert.alert_type == "brute_force",
            SecurityAlert.actor == username,
            SecurityAlert.triggered_at >= window_start,
            SecurityAlert.status == "open"
        ).first()

        # I only create a new alert if one doesn't already exist
        if not existing:
            alert = SecurityAlert(
                alert_type="brute_force",
                actor=username,
                description=(
                    f"{failure_count} failed login attempts for '{username}' "
                    f"from IP {ip_address} in {FAILED_LOGIN_WINDOW} minutes."
                )
            )
            db.session.add(alert)
            db.session.commit()


# This function checks if a user is making too many rapid asset changes
def check_rapid_updates(user_id):

    # I import here to avoid circular imports
    from core.models.log import AssetLog
    from core.models.security_alert import SecurityAlert

    # I calculate the start of my time window
    window_start = datetime.utcnow() - timedelta(minutes=RAPID_UPDATE_WINDOW)

    # I count how many updates this user made in the time window
    update_count = AssetLog.query.filter(
        AssetLog.user_id == user_id,
        AssetLog.action == "update",
        AssetLog.timestamp >= window_start
    ).count()

    # If there are too many, I create an alert
    if update_count >= RAPID_UPDATE_THRESHOLD:

        # I check if an open alert already exists for this user
        existing = SecurityAlert.query.filter(
            SecurityAlert.alert_type == "rapid_updates",
            SecurityAlert.actor == str(user_id),
            SecurityAlert.triggered_at >= window_start,
            SecurityAlert.status == "open"
        ).first()

        # I only add a new alert if there isn't one already
        if not existing:
            alert = SecurityAlert(
                alert_type="rapid_updates",
                actor=str(user_id),
                description=(
                    f"User ID {user_id} made {update_count} asset updates "
                    f"in {RAPID_UPDATE_WINDOW} minutes. Possible bulk tampering."
                )
            )
            db.session.add(alert)
            db.session.commit()


# This function logs when a user tries to access something they are not allowed to
def log_unauthorized_access(user_id, endpoint, ip_address):

    # I import here to avoid circular imports
    from core.models.security_alert import SecurityAlert

    # I create an alert describing the unauthorized access attempt
    alert = SecurityAlert(
        alert_type="unauthorized_access",
        actor=str(user_id),
        description=(
            f"User ID {user_id} tried to access '{endpoint}' from IP {ip_address}."
        )
    )

    # I save the alert to the database
    db.session.add(alert)
    db.session.commit()


# This function checks asset integrity and flags tampering
def check_asset_integrity(asset, user_id):

    # I import here to avoid circular imports
    from core.models.security_alert import SecurityAlert

    # I recalculate the hash and compare it to the stored one
    if not asset.verify_integrity():

        # I create an alert because the hash doesn't match — possible tampering
        alert = SecurityAlert(
            alert_type="integrity_violation",
            actor=str(user_id),
            description=(
                f"Asset '{asset.asset_name}' (ID: {asset.id}) failed integrity check. "
                f"Hash mismatch detected — possible unauthorized modification."
            )
        )
        db.session.add(alert)
        db.session.commit()

        # I return False to tell the caller the asset was tampered with
        return False

    # I return True to tell the caller the asset is clean
    return True
