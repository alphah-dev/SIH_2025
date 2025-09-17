"""
Define model relationships after all models are imported
"""
from app.utils.database import db

def setup_relationships():
    """Setup all model relationships after models are loaded"""
    
    # Import models
    from .train import Train
    from .section import Section
    from .schedule import Schedule
    from .route import Route
    
    # Train relationships
    Train.schedules = db.relationship('Schedule', back_populates='train', lazy=True, cascade='all, delete-orphan')
    Train.current_section = db.relationship('Section', back_populates='current_trains', foreign_keys='Train.current_section_id')
    
    # Section relationships
    Section.schedules = db.relationship('Schedule', back_populates='section', lazy=True)
    Section.current_trains = db.relationship('Train', back_populates='current_section', foreign_keys='Train.current_section_id')
    
    # Schedule relationships
    Schedule.train = db.relationship('Train', back_populates='schedules')
    Schedule.section = db.relationship('Section', back_populates='schedules')
    Schedule.route = db.relationship('Route')
