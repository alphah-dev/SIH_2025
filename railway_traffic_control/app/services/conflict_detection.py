from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from app.models.schedule import Schedule, Conflict, ConflictType
from app.models.section import Section
from app.utils.database import db

class ConflictDetectionService:
    def __init__(self):
        self.conflict_threshold_minutes = 10  # Minimum time gap to avoid conflicts
    
    def detect_all_conflicts(self, time_window_hours: int = 24) -> List[Dict]:
        """Detect all scheduling conflicts within a time window"""
        current_time = datetime.now()
        end_time = current_time + timedelta(hours=time_window_hours)
        
        # Get all pending/confirmed schedules in the time window
        schedules = Schedule.query.filter(
            Schedule.scheduled_arrival >= current_time,
            Schedule.scheduled_arrival <= end_time,
            Schedule.status.in_(['PENDING', 'CONFIRMED'])
        ).order_by(Schedule.section_id, Schedule.scheduled_arrival).all()
        
        conflicts = []
        
        # Group schedules by section
        section_schedules = {}
        for schedule in schedules:
            if schedule.section_id not in section_schedules:
                section_schedules[schedule.section_id] = []
            section_schedules[schedule.section_id].append(schedule)
        
        # Detect conflicts within each section
        for section_id, section_schedule_list in section_schedules.items():
            section_conflicts = self._detect_section_conflicts(section_id, section_schedule_list)
            conflicts.extend(section_conflicts)
        
        return conflicts
    
    def _detect_section_conflicts(self, section_id: int, schedules: List[Schedule]) -> List[Dict]:
        """Detect conflicts within a specific section"""
        section = Section.query.get(section_id)
        conflicts = []
        
        # Sort schedules by arrival time
        schedules.sort(key=lambda x: x.scheduled_arrival)
        
        for i in range(len(schedules) - 1):
            for j in range(i + 1, len(schedules)):
                conflict = self._check_schedule_conflict(schedules[i], schedules[j], section)
                if conflict:
                    conflicts.append(conflict)
        
        # Check capacity conflicts
        capacity_conflicts = self._detect_capacity_conflicts(section_id, schedules, section)
        conflicts.extend(capacity_conflicts)
        
        return conflicts
    
    def _check_schedule_conflict(self, schedule1: Schedule, schedule2: Schedule, section: Section) -> Dict:
        """Check if two schedules conflict"""
        # Calculate travel times
        travel_time1 = section.get_travel_time(schedule1.train.max_speed)
        travel_time2 = section.get_travel_time(schedule2.train.max_speed)
        
        # Calculate departure times
        departure1 = schedule1.scheduled_arrival + timedelta(minutes=travel_time1)
        departure2 = schedule2.scheduled_arrival + timedelta(minutes=travel_time2)
        
        # Check for timing conflicts
        time_gap = (schedule2.scheduled_arrival - departure1).total_seconds() / 60
        
        if time_gap < self.conflict_threshold_minutes and time_gap > -self.conflict_threshold_minutes:
            return {
                'type': ConflictType.TIMING.value,
                'section_id': section.id,
                'section_name': section.name,
                'primary_schedule': {
                    'id': schedule1.id,
                    'train_number': schedule1.train.train_number,
                    'arrival': schedule1.scheduled_arrival.isoformat(),
                    'departure': departure1.isoformat()
                },
                'secondary_schedule': {
                    'id': schedule2.id,
                    'train_number': schedule2.train.train_number,
                    'arrival': schedule2.scheduled_arrival.isoformat(),
                    'departure': departure2.isoformat()
                },
                'conflict_details': {
                    'time_gap_minutes': time_gap,
                    'severity': self._calculate_conflict_severity(time_gap, schedule1, schedule2)
                }
            }
        
        return None
    
    def _detect_capacity_conflicts(self, section_id: int, schedules: List[Schedule], section: Section) -> List[Dict]:
        """Detect capacity conflicts in a section"""
        conflicts = []
        
        # Create timeline of occupancy
        events = []
        for schedule in schedules:
            travel_time = section.get_travel_time(schedule.train.max_speed)
            departure_time = schedule.scheduled_arrival + timedelta(minutes=travel_time)
            
            events.append({
                'time': schedule.scheduled_arrival,
                'type': 'arrival',
                'schedule': schedule
            })
            events.append({
                'time': departure_time,
                'type': 'departure',
                'schedule': schedule
            })
        
        # Sort events by time
        events.sort(key=lambda x: x['time'])
        
        # Track occupancy
        current_occupancy = 0
        occupancy_schedules = []
        
        for event in events:
            if event['type'] == 'arrival':
                current_occupancy += 1
                occupancy_schedules.append(event['schedule'])
                
                if current_occupancy > section.max_trains:
                    conflicts.append({
                        'type': ConflictType.CAPACITY.value,
                        'section_id': section_id,
                        'section_name': section.name,
                        'conflict_time': event['time'].isoformat(),
                        'current_occupancy': current_occupancy,
                        'max_capacity': section.max_trains,
                        'involved_schedules': [
                            {
                                'id': s.id,
                                'train_number': s.train.train_number,
                                'priority': s.train.priority.name
                            } for s in occupancy_schedules
                        ]
                    })
            
            elif event['type'] == 'departure':
                current_occupancy -= 1
                occupancy_schedules.remove(event['schedule'])
        
        return conflicts
    
    def _calculate_conflict_severity(self, time_gap: float, schedule1: Schedule, schedule2: Schedule) -> str:
        """Calculate conflict severity based on time gap and train priorities"""
        # Priority-based severity
        priority1 = schedule1.train.get_priority_weight()
        priority2 = schedule2.train.get_priority_weight()
        
        if abs(time_gap) < 2:  # Less than 2 minutes
            return "CRITICAL"
        elif abs(time_gap) < 5:  # Less than 5 minutes
            return "HIGH"
        elif min(priority1, priority2) <= 2:  # High priority trains involved
            return "HIGH"
        else:
            return "MEDIUM"
