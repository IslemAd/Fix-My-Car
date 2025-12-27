from flask import Flask
from flask_cors import CORS
from config import config


def create_app(config_name='default'):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    # Allow CORS for frontend (development and production)
    CORS(app, 
         origins=["http://localhost:3000", "http://127.0.0.1:3000"],
         allow_headers=["Content-Type", "Authorization"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.diagnosis import diagnosis_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(diagnosis_bp, url_prefix='/api/diagnosis')

    return app

