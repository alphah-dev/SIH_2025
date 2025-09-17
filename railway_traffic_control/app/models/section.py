from app.utils.database import db, TimestampMixin
from enum import Enum

class SectionType(Enum):
    SINGLE_LINE = "SINGLE_LINE"
    DOUBLE_LINE = "DOUBLE_LINE"
    MULTIPLE_LINE = "MULTIPLE_LINE"

class SignalType(Enum):
    AUTOMATIC = "AUTOMATIC"
    SEMI_AUTOMATIC = "SEMI_AUTOMATIC"
    MANUAL = "MANUAL"

class Section(db.Model, TimestampMixin):
    __tablename__ = 'sections'
    
    id = db.Column(db.Integer, primary_key=True)
    section_code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    section_type = db.Column(db.Enum(SectionType), nullable=False)
    signal_type = db.Column(db.Enum(SignalType), nullable=False)
    
    # Physical characteristics
    length = db.Column(db.Float, nullable=False)  # km
    max_speed_limit = db.Column(db.Integer, default=120)  # km/h
    gradient = db.Column(db.Float, default=0.0)  # percentage
    curve_radius = db.Column(db.Float, nullable=True)  # meters
    
    # Capacity and operational parameters
    max_trains = db.Column(db.Integer, default=3)
    min_headway = db.Column(db.Integer, default=5)  # minutes
    platform_count = db.Column(db.Integer, default=1)
    
    # Operational status
    is_operational = db.Column(db.Boolean, default=True)
    maintenance_window_start = db.Column(db.Time, nullable=True)
    maintenance_window_end = db.Column(db.Time, nullable=True)
    
    # Network connectivity
    from_station = db.Column(db.String(100), nullable=False)
    to_station = db.Column(db.String(100), nullable=False)
    
    def __repr__(self):
        return f'<Section {self.section_code}: {self.from_station} - {self.to_station}>'
    
    def get_current_occupancy(self):
        """Get current number of trains in section"""
        from app.models.train import Train
        return Train.query.filter_by(current_section_id=self.id).count()
    
    def is_available(self):
        """Check if section is available for new trains"""
        return (self.is_operational and 
                self.get_current_occupancy() < self.max_trains)
    
    def get_travel_time(self, train_speed=None):
        """Calculate travel time for section"""
        speed = min(train_speed or self.max_speed_limit, self.max_speed_limit)
        return (self.length / speed) * 60  # minutes
