from flask import Flask
from flask_cors import CORS
from flask_restful import Api
from app.config import config
from app.utils.database import init_db
from app.schemas import init_ma
from datetime import datetime
import logging

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    init_db(app)
    init_ma(app)
    
    # Import all models AFTER db initialization to avoid circular imports
    with app.app_context():
        from app.models import train, section, route, schedule
    
    # Enable CORS for all routes
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Create API instance
    api = Api(app)
    
    # Import and register routes AFTER models are loaded
    from app.api.train_routes import register_train_routes
    from app.api.section_routes import register_section_routes
    from app.api.schedule_routes import register_schedule_routes
    from app.api.optimization_routes import register_optimization_routes
    
    register_train_routes(api)
    register_section_routes(api)
    register_schedule_routes(api)
    register_optimization_routes(api)
    
    # Configure logging
    if not app.debug:
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s %(levelname)s %(name)s %(message)s'
        )
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        }
    
    # API documentation endpoint
    @app.route('/api/docs')
    def api_docs():
        return {
            'api_version': '1.0.0',
            'endpoints': {
                'trains': '/api/trains',
                'sections': '/api/sections',
                'schedules': '/api/schedules',
                'optimization': '/api/sections/<id>/optimize',
                'conflicts': '/api/conflicts',
                'decisions': '/api/sections/<id>/decisions',
                'metrics': '/api/sections/<id>/metrics',
                'simulation': '/api/sections/<id>/simulate'
            },
            'documentation': 'Railway Traffic Control System API'
        }
    
    return app
