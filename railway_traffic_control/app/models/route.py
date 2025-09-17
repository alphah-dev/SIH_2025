from app.utils.database import db, TimestampMixin

class Route(db.Model, TimestampMixin):
    __tablename__ = 'routes'
    
    id = db.Column(db.Integer, primary_key=True)
    route_code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    origin_station = db.Column(db.String(100), nullable=False)
    destination_station = db.Column(db.String(100), nullable=False)
    
    # Route characteristics
    total_distance = db.Column(db.Float, nullable=False)  # km
    estimated_duration = db.Column(db.Integer, nullable=False)  # minutes
    
    # Operational parameters
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Route {self.route_code}: {self.origin_station} - {self.destination_station}>'

class RouteSection(db.Model, TimestampMixin):
    __tablename__ = 'route_sections'
    
    id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(db.Integer, db.ForeignKey('routes.id'), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=False)
    sequence_order = db.Column(db.Integer, nullable=False)
    
    # Timing parameters
    scheduled_arrival = db.Column(db.Time, nullable=True)
    scheduled_departure = db.Column(db.Time, nullable=True)
    halt_duration = db.Column(db.Integer, default=0)  # minutes
    
    __table_args__ = (db.UniqueConstraint('route_id', 'sequence_order', name='unique_route_sequence'),)
