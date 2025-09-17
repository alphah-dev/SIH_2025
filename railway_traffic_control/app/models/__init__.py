# Import all models to ensure they're registered with SQLAlchemy
from .train import Train, TrainType, TrainPriority, TrainStatus
from .section import Section, SectionType, SignalType
from .route import Route, RouteSection
from .schedule import Schedule, ScheduleStatus, Conflict, ConflictType

# Make sure all models are available
__all__ = [
    'Train', 'TrainType', 'TrainPriority', 'TrainStatus',
    'Section', 'SectionType', 'SignalType', 
    'Route', 'RouteSection',
    'Schedule', 'ScheduleStatus', 'Conflict', 'ConflictType'
]
