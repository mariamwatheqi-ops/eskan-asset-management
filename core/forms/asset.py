# I imported FlaskForm as the base class
from flask_wtf import FlaskForm

# I imported the field types I need for the asset form
from wtforms import StringField, SelectField, TextAreaField, DateField, SubmitField

# I imported validators to make sure required fields are filled in
from wtforms.validators import DataRequired, Optional, Length


# This is the form for adding or editing an asset
class AssetForm(FlaskForm):

    # I need the asset name — this is required
    asset_name = StringField("Asset Name", validators=[DataRequired(), Length(max=120)])

    # I need the asset type — the choices come from the database and are set in the route
    asset_type_id = SelectField("Asset Type", coerce=int, validators=[Optional()])

    # This stores who the asset is assigned to
    assigned_to = StringField("Assigned To", validators=[Optional(), Length(max=100)])

    # This stores the current status of the asset
    status = SelectField("Status", choices=[
        ("Active", "Active"),
        ("Inactive", "Inactive"),
        ("Retired", "Retired"),
        ("Under Maintenance", "Under Maintenance")
    ])

    # This stores when the asset was purchased
    purchase_date = DateField("Purchase Date", validators=[Optional()])

    # I let the user select the sensitivity level — affects the risk score
    sensitivity = SelectField("Sensitivity", choices=[
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High")
    ])

    # I let the user select the criticality level — also affects the risk score
    criticality = SelectField("Criticality", choices=[
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
        ("Critical", "Critical")
    ])

    # This is an optional description of the asset
    description = TextAreaField("Description", validators=[Optional()])

    # This stores compliance tags like ISO27001, CBB
    compliance_tags = StringField("Compliance Tags (comma separated)", validators=[Optional()])

    # This is the button to save the asset
    submit = SubmitField("Save Asset")
