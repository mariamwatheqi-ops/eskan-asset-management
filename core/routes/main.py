# I imported Flask tools for routing and rendering pages
from flask import Blueprint, render_template

# I imported login_required to protect the dashboard
from flask_login import login_required, current_user

# I imported my models to get data for the dashboard
from core.models.asset import Asset
from core.models.log import AssetLog, LoginLog
from core.models.security_alert import SecurityAlert

# I created a Blueprint called "main" for the dashboard and general pages
main_bp = Blueprint("main", __name__)


# This is the main dashboard page
@main_bp.route("/dashboard")
@login_required
def dashboard():

    # I count the total number of assets in the database
    total_assets = Asset.query.count()

    # I count how many assets are in each risk level
    critical_count = Asset.query.filter_by(risk_level="Critical").count()
    high_count = Asset.query.filter_by(risk_level="High").count()
    medium_count = Asset.query.filter_by(risk_level="Medium").count()
    low_count = Asset.query.filter_by(risk_level="Low").count()

    # I get the 5 most recent asset log entries
    recent_logs = AssetLog.query.order_by(AssetLog.timestamp.desc()).limit(5).all()

    # I count how many open security alerts there are
    open_alerts = SecurityAlert.query.filter_by(status="open").count()

    # I pass all the data to the dashboard template
    return render_template("dashboard/index.html",
        total_assets=total_assets,
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        recent_logs=recent_logs,
        open_alerts=open_alerts
    )


# This route shows the full audit log page
@main_bp.route("/logs")
@login_required
def logs():

    # I block viewers from seeing the logs
    if not current_user.is_auditor():
        return render_template("errors/403.html"), 403

    # I get all asset logs, newest first
    asset_logs = AssetLog.query.order_by(AssetLog.timestamp.desc()).all()

    # I get all login logs, newest first
    login_logs = LoginLog.query.order_by(LoginLog.timestamp.desc()).all()

    # I show the logs page with both log lists
    return render_template("dashboard/logs.html",
        asset_logs=asset_logs,
        login_logs=login_logs
    )


# This route shows the security alerts page — admins only
@main_bp.route("/alerts")
@login_required
def alerts():

    # I block anyone who is not an admin
    if not current_user.is_admin():
        return render_template("errors/403.html"), 403

    # I get all security alerts, newest first
    all_alerts = SecurityAlert.query.order_by(SecurityAlert.triggered_at.desc()).all()

    # I show the alerts page
    return render_template("dashboard/alerts.html", alerts=all_alerts)
