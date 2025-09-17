from app.utils.database import db, TimestampMixin
from datetime import datetime, timezone
from enum import Enum

class ScheduleStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    DELAYED = "DELAYED"
    CANCELLED = "CANCELLED"

class ConflictType(Enum):
    TIMING = "TIMING"
    CAPACITY = "CAPACITY"
    PRIORITY = "PRIORITY"
    MAINTENANCE = "MAINTENANCE"

class Schedule(db.Model, TimestampMixin):
    __tablename__ = 'schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    train_id = db.Column(db.Integer, db.ForeignKey('trains.id'), nullable=False)
    route_id = db.Column(db.Integer, db.ForeignKey('routes.id'), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=False)
    
    # Scheduling details
    scheduled_date = db.Column(db.Date, nullable=False)
    scheduled_arrival = db.Column(db.DateTime, nullable=False)
    scheduled_departure = db.Column(db.DateTime, nullable=False)
    
    # Actual timing
    actual_arrival = db.Column(db.DateTime, nullable=True)
    actual_departure = db.Column(db.DateTime, nullable=True)
    
    # Status and priority
    status = db.Column(db.Enum(ScheduleStatus), default=ScheduleStatus.PENDING)
    priority_override = db.Column(db.Integer, nullable=True)
    
    # Performance metrics
    delay_minutes = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<Schedule Train:{self.train_id} Section:{self.section_id} Date:{self.scheduled_date}>'
    
    def calculate_delay(self):
        """Calculate delay in minutes"""
        if self.actual_arrival and self.scheduled_arrival:
            delay = (self.actual_arrival - self.scheduled_arrival).total_seconds() / 60
            return max(0, int(delay))
        return 0
    
    def update_delay(self):
        """Update delay field based on actual vs scheduled times"""
        self.delay_minutes = self.calculate_delay()

class Conflict(db.Model, TimestampMixin):
    __tablename__ = 'conflicts'
    
    id = db.Column(db.Integer, primary_key=True)
    conflict_type = db.Column(db.Enum(ConflictType), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=False)
    
    # Involved schedules
    primary_schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'), nullable=False)
    secondary_schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'), nullable=True)
    
    # Conflict details
    detected_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    resolved_at = db.Column(db.DateTime, nullable=True)
    is_resolved = db.Column(db.Boolean, default=False)
    
    # Resolution details
    resolution_strategy = db.Column(db.String(100), nullable=True)
    resolution_notes = db.Column(db.Text, nullable=True)
