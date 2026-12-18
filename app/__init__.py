# app/__init__.py
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import logging

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login' # Route function name for login page
login_manager.login_message_category = 'info' # Bootstrap category for flash message

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
        logging.info(f"Instance folder created at {app.instance_path}")
    except OSError:
        logging.info(f"Instance folder already exists at {app.instance_path}")
        pass # Already exists

    # Initialize Flask extensions here
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints here
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.routes import bp as main_bp
    app.register_blueprint(main_bp)

    # Define user loader function for Flask-Login
    from app.models import User
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id)) # Use db.session.get for primary key lookup

    # Create database tables if they don't exist
    with app.app_context():
        # Check if DB file exists before creating tables (useful for SQLite)
        db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
        if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///') and not os.path.exists(os.path.join(app.instance_path, '..', db_path)):
             print("Database file does not exist, creating tables...")
             db.create_all()
        elif not app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
            # For other DBs, create_all might be needed differently or handled by migrations
             db.create_all()
        else:
            print("Database file exists.")


    # Simple route for testing
    @app.route('/test/')
    def test_page():
        return '<h1>Testing the Flask Application Factory Pattern</h1>'

    print("App created successfully.")
    print(f"Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"Instance path: {app.instance_path}")

    return app