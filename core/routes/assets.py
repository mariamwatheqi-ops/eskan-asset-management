# I imported the Flask tools I need
from flask import Blueprint, render_template, redirect, url_for, flash, request

# I imported login_required to protect these routes from non-logged-in users
from flask_login import login_required, current_user

# I imported my database object
from core.extensions import db

# I imported my Asset model
from core.models.asset import Asset

# I imported AssetType so I can populate the type dropdown
from core.models.asset_type import AssetType

# I imported AssetRiskScore to save a score record every time I calculate risk
from core.models.asset_risk_score import AssetRiskScore

# I imported AssetLog to record every action done to an asset
from core.models.log import AssetLog

# I imported my asset form
from core.forms.asset import AssetForm

# I imported my security utilities for integrity checking and rapid update detection
from core.utils.security import check_rapid_updates, check_asset_integrity

# I created a Blueprint called "assets" to group all asset routes
assets_bp = Blueprint("assets", __name__)


# This route shows the full list of all assets
@assets_bp.route("/")
@login_required
def list_assets():

    # I get all assets from the database
    assets = Asset.query.order_by(Asset.created_at.desc()).all()

    # I show the asset list page
    return render_template("assets/list.html", assets=assets)


# This route shows the details of a single asset
@assets_bp.route("/<int:asset_id>")
@login_required
def view_asset(asset_id):

    # I get the asset by ID — if it doesn't exist, Flask returns a 404 error
    asset = Asset.query.get_or_404(asset_id)

    # I check if the asset has been tampered with
    check_asset_integrity(asset, current_user.id)

    # I log that this user viewed the asset
    log = AssetLog(
        user_id=current_user.id,
        asset_id=asset.id,
        action="view",
        detail=f"Viewed asset: {asset.asset_name}"
    )
    db.session.add(log)
    db.session.commit()

    # I show the asset detail page
    return render_template("assets/view.html", asset=asset)


# This route lets admins add a new asset
@assets_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_asset():

    # I block viewers and auditors from adding assets
    if not current_user.is_admin():
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for("assets.list_assets"))

    # I create the asset form
    form = AssetForm()

    # I populate the asset type dropdown from the database
    form.asset_type_id.choices = [
        (t.id, t.name) for t in AssetType.query.order_by(AssetType.name).all()
    ]

    # I check if the form was submitted and all inputs are valid
    if form.validate_on_submit():

        # I create a new Asset object with the form data
        asset = Asset(
            asset_name=form.asset_name.data,
            asset_type_id=form.asset_type_id.data,
            assigned_to=form.assigned_to.data,
            status=form.status.data,
            purchase_date=form.purchase_date.data,
            sensitivity=form.sensitivity.data,
            criticality=form.criticality.data,
            description=form.description.data,
            compliance_tags=form.compliance_tags.data
        )

        # I calculate the risk score based on sensitivity and criticality
        asset.calculate_risk()

        # I generate and store the SHA-256 integrity hash
        asset.set_integrity_hash()

        # I save the new asset to the database
        db.session.add(asset)
        db.session.flush()  # I flush so the asset gets an ID before I save the score

        # I save a risk score record for this asset
        score_record = AssetRiskScore(
            asset_id=asset.id,
            calculated_by=current_user.id,
            sensitivity=asset.sensitivity,
            criticality=asset.criticality,
            risk_score=asset.risk_score,
            risk_level=asset.risk_level,
            integrity_hash=asset.integrity_hash
        )
        db.session.add(score_record)

        # I log the creation action
        log = AssetLog(
            user_id=current_user.id,
            asset_id=asset.id,
            action="create",
            detail=f"Created asset: {asset.asset_name}"
        )
        db.session.add(log)

        # I commit everything to the database at once
        db.session.commit()

        flash(f"Asset '{asset.asset_name}' added successfully.", "success")
        return redirect(url_for("assets.list_assets"))

    # I show the add asset page with the form
    return render_template("assets/form.html", form=form, title="Add New Asset")


# This route lets admins edit an existing asset
@assets_bp.route("/edit/<int:asset_id>", methods=["GET", "POST"])
@login_required
def edit_asset(asset_id):

    # I block viewers and auditors
    if not current_user.is_admin():
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for("assets.list_assets"))

    # I get the asset — 404 if it doesn't exist
    asset = Asset.query.get_or_404(asset_id)

    # I check asset integrity before allowing edits
    check_asset_integrity(asset, current_user.id)

    # I pre-fill the form with the existing asset data
    form = AssetForm(obj=asset)

    # I populate the asset type dropdown
    form.asset_type_id.choices = [
        (t.id, t.name) for t in AssetType.query.order_by(AssetType.name).all()
    ]

    # I check if the form was submitted and valid
    if form.validate_on_submit():

        # I update the asset fields with the new form data
        asset.asset_name = form.asset_name.data
        asset.asset_type_id = form.asset_type_id.data
        asset.assigned_to = form.assigned_to.data
        asset.status = form.status.data
        asset.purchase_date = form.purchase_date.data
        asset.sensitivity = form.sensitivity.data
        asset.criticality = form.criticality.data
        asset.description = form.description.data
        asset.compliance_tags = form.compliance_tags.data

        # I recalculate the risk score with the new values
        asset.calculate_risk()

        # I regenerate the integrity hash after the update
        asset.set_integrity_hash()

        # I save a new risk score record for this update
        score_record = AssetRiskScore(
            asset_id=asset.id,
            calculated_by=current_user.id,
            sensitivity=asset.sensitivity,
            criticality=asset.criticality,
            risk_score=asset.risk_score,
            risk_level=asset.risk_level,
            integrity_hash=asset.integrity_hash
        )
        db.session.add(score_record)

        # I log the update action
        log = AssetLog(
            user_id=current_user.id,
            asset_id=asset.id,
            action="update",
            detail=f"Updated asset: {asset.asset_name}"
        )
        db.session.add(log)

        # I save everything to the database
        db.session.commit()

        # I run the rapid update check after saving
        check_rapid_updates(current_user.id)

        flash(f"Asset '{asset.asset_name}' updated successfully.", "success")
        return redirect(url_for("assets.list_assets"))

    # I show the edit page with the pre-filled form
    return render_template("assets/form.html", form=form, title="Edit Asset")


# This route lets admins delete an asset
@assets_bp.route("/delete/<int:asset_id>", methods=["POST"])
@login_required
def delete_asset(asset_id):

    # I block anyone who is not an admin
    if not current_user.is_admin():
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for("assets.list_assets"))

    # I get the asset — 404 if not found
    asset = Asset.query.get_or_404(asset_id)

    # I save the name before deleting so I can use it in the log
    asset_name = asset.asset_name

    # I log the delete action before removing the asset
    log = AssetLog(
        user_id=current_user.id,
        asset_id=asset.id,
        action="delete",
        detail=f"Deleted asset: {asset_name}"
    )
    db.session.add(log)

    # I delete the asset from the database
    db.session.delete(asset)
    db.session.commit()

    flash(f"Asset '{asset_name}' deleted.", "warning")
    return redirect(url_for("assets.list_assets"))
