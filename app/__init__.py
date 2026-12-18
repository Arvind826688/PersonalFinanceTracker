# app/__init__.py
import logging
import os
from datetime import datetime, timezone

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from config import Config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'  # Route function name for login page
login_manager.login_message_category = 'info'  # Bootstrap category for flash message


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
        logging.info("Instance folder created at %s", app.instance_path)
    except OSError:
        logging.info("Instance folder already exists at %s", app.instance_path)

    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)

    # Define user loader function for Flask-Login
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Template globals available in every Jinja2 template
    @app.context_processor
    def inject_globals():
        return {'current_year': datetime.now(timezone.utc).year}

    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()

    return app
