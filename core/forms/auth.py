# I imported FlaskForm as the base class for all my forms
from flask_wtf import FlaskForm

# I imported the field types I need
from wtforms import StringField, PasswordField, SelectField, SubmitField

# I imported validators to check the form inputs are correct
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

# I imported User so I can check if username or email already exists
from core.models.user import User


# This is the login form — shown on the login page
class LoginForm(FlaskForm):

    # I need the user to enter their username
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])

    # I need the user to enter their password
    password = PasswordField("Password", validators=[DataRequired()])

    # This is the button to submit the form
    submit = SubmitField("Login")


# This is the register form — only admins can use this
class RegisterForm(FlaskForm):

    # I need a username between 3 and 80 characters
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])

    # I need a valid email address
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])

    # I need a password that is at least 8 characters long
    password = PasswordField("Password", validators=[
        DataRequired(), Length(min=8, message="Password must be at least 8 characters")
    ])

    # I ask the user to type the password again to confirm it matches
    confirm_password = PasswordField("Confirm Password", validators=[
        DataRequired(), EqualTo("password", message="Passwords must match")
    ])

    # I let the admin pick a role for the new user
    role = SelectField("Role", choices=[
        ("viewer", "Viewer — read only"),
        ("auditor", "Auditor — read and view logs"),
        ("admin", "Admin — full access")
    ], default="viewer")

    # This is the button to submit the form
    submit = SubmitField("Create Account")

    # I check the database to make sure the username is not already taken
    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError("Username already taken. Please choose another.")

    # I check the database to make sure the email is not already registered
    def validate_email(self, email):
        if User.query.filter_by(email=email.data).first():
            raise ValidationError("Email already registered.")
