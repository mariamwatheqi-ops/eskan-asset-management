# I imported the Flask tools I need for routing, redirecting, and showing messages
from flask import Blueprint, render_template, redirect, url_for, flash, request

# I imported Flask-Login tools to handle login, logout, and session management
from flask_login import login_user, logout_user, login_required, current_user

# I imported my database object
from core.extensions import db

# I imported my User model to look up users in the database
from core.models.user import User

# I imported my LoginLog model to record every login attempt
from core.models.log import LoginLog

# I imported my login and register forms
from core.forms.auth import LoginForm, RegisterForm

# I imported my brute force detection function
from core.utils.security import check_brute_force

# I created a Blueprint called "auth" to group all auth routes together
auth_bp = Blueprint("auth", __name__)


# This route shows the login page and handles the login form submission
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    # If the user is already logged in, I send them straight to the dashboard
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    # I create my login form
    form = LoginForm()

    # I check if the form was submitted and all inputs are valid
    if form.validate_on_submit():

        # I look up the user by their username in the database
        user = User.query.filter_by(username=form.username.data).first()

        # I check if the user exists and the password is correct
        if user and user.check_password(form.password.data):

            # I log the user into the session
            login_user(user)

            # I record this successful login in the login_logs table
            log = LoginLog(
                user_id=user.id,
                username_attempted=form.username.data,
                result="success",
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()

            # I show the user a welcome message
            flash(f"Welcome back, {user.username}!", "success")

            # I send the user to the page they were trying to visit, or the dashboard
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.dashboard"))

        else:
            # I record this failed login attempt
            log = LoginLog(
                user_id=None,
                username_attempted=form.username.data,
                result="failure",
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()

            # I run the brute force check after every failed login
            check_brute_force(form.username.data, request.remote_addr)

            # I show a vague error message on purpose — for security
            flash("Invalid username or password.", "danger")

    # I show the login page with the form
    return render_template("auth/login.html", form=form)


# This route logs the user out and clears their session
@auth_bp.route("/logout")
@login_required
def logout():

    # I log the user out
    logout_user()

    # I show a goodbye message
    flash("You have been logged out successfully.", "info")

    # I send them back to the login page
    return redirect(url_for("auth.login"))


# This route lets admins create new user accounts
@auth_bp.route("/register", methods=["GET", "POST"])
@login_required
def register():

    # I block anyone who is not an admin
    if not current_user.is_admin():
        flash("Access denied. Admins only.", "danger")
        return redirect(url_for("main.dashboard"))

    # I create the registration form
    form = RegisterForm()

    # I check if the form was submitted and all inputs are valid
    if form.validate_on_submit():

        # I create a new user object with the submitted data
        new_user = User(
            username=form.username.data,
            email=form.email.data,
            role=form.role.data
        )

        # I hash the password before saving — never store plain text
        new_user.set_password(form.password.data)

        # I save the new user to the database
        db.session.add(new_user)
        db.session.commit()

        # I show a success message
        flash(f"Account created for {new_user.username} ({new_user.role}).", "success")
        return redirect(url_for("auth.register"))

    # I show the registration page with the form
    return render_template("auth/register.html", form=form)
