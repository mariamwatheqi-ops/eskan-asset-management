# I imported SQLAlchemy to connect Flask to my MySQL database
from flask_sqlalchemy import SQLAlchemy

# I imported Bcrypt to hash passwords securely
from flask_bcrypt import Bcrypt

# I imported LoginManager to handle user sessions
from flask_login import LoginManager

# I imported CSRFProtect to protect all my forms from cross-site attacks
from flask_wtf.csrf import CSRFProtect

# I create the database object — I connect it to the app later in the factory
db = SQLAlchemy()

# I create the bcrypt object — used to hash and check passwords
bcrypt = Bcrypt()

# I create the login manager — handles who is logged in
login_manager = LoginManager()

# I create the csrf protection object — protects all forms
csrf = CSRFProtect()

# I tell Flask-Login where to send users if they try to access a protected page
login_manager.login_view = "auth.login"

# I set the flash message category when login is required
login_manager.login_message_category = "warning"
