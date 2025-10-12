"""Flask application factory."""

from flask import Flask, jsonify
from flasgger import Swagger
from config import get_config
from routes.student_routes import student_bp


def create_app(config_name: str = None) -> Flask:
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Initialize Swagger
    swagger = Swagger(app, template={
        "swagger": "2.0",
        "info": {
            "title": config.API_TITLE,
            "description": config.API_DESCRIPTION,
            "version": config.API_VERSION
        },
        "host": "localhost:5000",
        "basePath": "/",
        "schemes": ["http", "https"]
    })
    
    # Register blueprints
    app.register_blueprint(student_bp)
    
    # Root endpoint
    @app.route('/')
    def home():
        """API home endpoint with links to documentation."""
        return jsonify({
            "message": config.API_TITLE,
            "version": config.API_VERSION,
            "documentation": "Visit /apidocs for interactive API documentation",
            "endpoints": {
                "students": "/students",
                "swagger_ui": "/apidocs"
            }
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Endpoint not found"}), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed"}), 405
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500
    
    return app
