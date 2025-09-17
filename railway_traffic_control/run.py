#!/usr/bin/env python3
"""
Railway Traffic Control System - Main Application Entry Point
"""
import os
from app import create_app
from app.utils.database import db

# Create app instance
config_name = os.environ.get('FLASK_CONFIG', 'development')
app = create_app(config_name)

@app.cli.command()
def init_db():
    """Initialize the database with sample data"""
    print("Initializing database...")
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Add sample data
        create_sample_data()
        
        print("Database initialized successfully!")

def create_sample_data():
    """Create sample data for testing"""
    from app.models.train import Train, TrainType, TrainPriority
    from app.models.section import Section, SectionType, SignalType
    
    # Sample sections
    sections = [
        Section(
            section_code="DEL-GZB-01",
            name="Delhi-Ghaziabad Section 1",
            section_type=SectionType.DOUBLE_LINE,
            signal_type=SignalType.AUTOMATIC,
            length=25.5,
            max_speed_limit=110,
            max_trains=4,
            min_headway=3,
            from_station="New Delhi",
            to_station="Ghaziabad"
        ),
        Section(
            section_code="GZB-MBD-02",
            name="Ghaziabad-Moradabad Section 2",
            section_type=SectionType.SINGLE_LINE,
            signal_type=SignalType.SEMI_AUTOMATIC,
            length=156.8,
            max_speed_limit=120,
            max_trains=2,
            min_headway=5,
            from_station="Ghaziabad",
            to_station="Moradabad"
        )
    ]
    
    # Sample trains
    trains = [
        Train(
            train_number="12001",
            name="Shatabdi Express",
            train_type=TrainType.EXPRESS,
            priority=TrainPriority.HIGH,
            max_speed=150,
            length=400,
            weight=800
        ),
        Train(
            train_number="12002",
            name="Rajdhani Express",
            train_type=TrainType.EXPRESS,
            priority=TrainPriority.CRITICAL,
            max_speed=140,
            length=450,
            weight=900
        ),
        Train(
            train_number="54321",
            name="Local Passenger",
            train_type=TrainType.PASSENGER,
            priority=TrainPriority.MEDIUM,
            max_speed=80,
            length=200,
            weight=400
        )
    ]
    
    # Add to database
    for section in sections:
        db.session.add(section)
    
    for train in trains:
        db.session.add(train)
    
    db.session.commit()
    print(f"Added {len(sections)} sections and {len(trains)} trains")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    print("🚂 Railway Traffic Control System Starting...")
    print(f"🌐 Server: http://localhost:{port}")
    print(f"📚 API Documentation: http://localhost:{port}/api/docs")
    print(f"💚 Health Check: http://localhost:{port}/health")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
