from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

def init_db(app):
    """Initialize database with app context"""
    db.init_app(app)
    
    # Import all models to register them
    with app.app_context():
        from app.models import train, section, route, schedule
        
        # Create all tables
        db.create_all()
        
        # Setup relationships after models are loaded
        try:
            from app.models.relationships import setup_relationships
            setup_relationships()
        except ImportError:
            pass  # Skip if relationships file doesn't exist

class TimestampMixin:
    """Mixin for adding timestamp fields"""
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), 
                          onupdate=lambda: datetime.now(timezone.utc))
