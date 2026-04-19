# I imported Flask to create my application
from flask import Flask

# I imported my config dictionary
from config import config

# I imported all my extensions
from core.extensions import db, bcrypt, login_manager, csrf


# This is my application factory — I call this function to create the Flask app
def create_app(config_name="default"):

    # I create the Flask application object
    app = Flask(__name__)

    # I load the correct config settings into the app
    app.config.from_object(config[config_name])

    # I connect SQLAlchemy to the app
    db.init_app(app)

    # I connect Bcrypt to the app
    bcrypt.init_app(app)

    # I connect Flask-Login to the app
    login_manager.init_app(app)

    # I connect CSRF protection to the app
    csrf.init_app(app)

    # I tell Flask-Login how to load a user by their ID from the database
    from core.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # I register the auth blueprint
    from core.routes.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    # I register the assets blueprint
    from core.routes.assets import assets_bp
    app.register_blueprint(assets_bp, url_prefix="/assets")

    # I register the main blueprint
    from core.routes.main import main_bp
    app.register_blueprint(main_bp)

    # I create all the database tables and seed default data
    with app.app_context():

        # I import all models so SQLAlchemy knows about them
        import core.models

        # I create all tables that don't exist yet
        db.create_all()

        # I seed the default roles into the database
        from core.models.role import Role
        Role.seed_defaults()

        # I seed the default asset types into the database
        from core.models.asset_type import AssetType
        AssetType.seed_defaults()

    # I return the Flask app object — NOT the module
    return app
