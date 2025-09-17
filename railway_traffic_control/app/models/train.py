from app.utils.database import db, TimestampMixin
from datetime import datetime, timezone
from enum import Enum

class TrainType(Enum):
    EXPRESS = "EXPRESS"
    PASSENGER = "PASSENGER"
    FREIGHT = "FREIGHT"
    SUBURBAN = "SUBURBAN"
    SPECIAL = "SPECIAL"
    MAINTENANCE = "MAINTENANCE"

class TrainPriority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class TrainStatus(Enum):
    SCHEDULED = "SCHEDULED"
    RUNNING = "RUNNING"
    DELAYED = "DELAYED"
    HALTED = "HALTED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

class Train(db.Model, TimestampMixin):
    __tablename__ = 'trains'
    
    id = db.Column(db.Integer, primary_key=True)
    train_number = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    train_type = db.Column(db.Enum(TrainType), nullable=False)
    priority = db.Column(db.Enum(TrainPriority), nullable=False)
    status = db.Column(db.Enum(TrainStatus), default=TrainStatus.SCHEDULED)
    
    # Technical specifications
    max_speed = db.Column(db.Integer, default=120)  # km/h
    length = db.Column(db.Float, default=500.0)  # meters
    weight = db.Column(db.Float, default=1000.0)  # tonnes
    
    # Current position and timing
    current_section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=True)
    scheduled_departure = db.Column(db.DateTime, nullable=True)
    actual_departure = db.Column(db.DateTime, nullable=True)
    scheduled_arrival = db.Column(db.DateTime, nullable=True)
    actual_arrival = db.Column(db.DateTime, nullable=True)
    
    # Delay tracking
    current_delay = db.Column(db.Integer, default=0)  # minutes
    
    def __repr__(self):
        return f'<Train {self.train_number}: {self.name}>'
    
    def get_priority_weight(self):
        """Get numerical priority for optimization"""
        return self.priority.value
    
    def is_delayed(self):
        """Check if train is currently delayed"""
        return self.current_delay > 0
    
    def calculate_delay(self):
        """Calculate current delay in minutes"""
        if not self.scheduled_arrival or not self.actual_arrival:
            return 0
        
        delay = (self.actual_arrival - self.scheduled_arrival).total_seconds() / 60
        return max(0, int(delay))
