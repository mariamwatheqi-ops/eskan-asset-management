# I imported os so I can read environment variables
import os

# I imported load_dotenv so my .env file gets loaded automatically
from dotenv import load_dotenv

# I imported timedelta to set session timeout as a time value
from datetime import timedelta

# I load the .env file so all my secret values are available
load_dotenv()


# This is my base config class — all other configs inherit from this
class Config:

    # I get the secret key from the environment — this protects sessions and CSRF tokens
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-in-production")

    # I get the database URL from the environment — this connects Flask to MySQL
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:yourpassword@localhost/asset_management"
    )

    # I turn this off because I don't need SQLAlchemy to track every change in memory
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # I get my Fernet encryption key from the environment
    FERNET_KEY = os.environ.get("FERNET_KEY", "")

    # I set sessions to expire after 30 minutes of inactivity
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # I make the session cookie inaccessible to JavaScript for security
    SESSION_COOKIE_HTTPONLY = True

    # I protect the cookie from being sent on cross-site requests
    SESSION_COOKIE_SAMESITE = "Lax"

    # I turn on CSRF protection for all my forms
    WTF_CSRF_ENABLED = True


# This is my development config — I turn on debug mode
class DevelopmentConfig(Config):
    DEBUG = True


# This is my production config — debug is off and cookies require HTTPS
class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


# I create a dictionary so I can pick the config by name in my app factory
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}
