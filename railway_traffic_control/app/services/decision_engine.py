from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from app.models.train import Train, TrainPriority, TrainStatus
from app.models.section import Section
from app.models.schedule import Schedule, ScheduleStatus
from app.services.conflict_detection import ConflictDetectionService
from app.services.optimization_service import OptimizationService
from app.utils.database import db
import logging

logger = logging.getLogger(__name__)

class DecisionEngine:
    def __init__(self):
        self.conflict_detector = ConflictDetectionService()
        self.optimizer = OptimizationService()
        
    def make_real_time_decision(self, section_id: int, disruption_data: Dict = None) -> Dict:
        """
        Make real-time decisions for train movements in a section
        """
        try:
            section = Section.query.get(section_id)
            if not section or not section.is_operational:
                return {"error": "Section not available"}
            
            # Get current situation
            current_situation = self._assess_current_situation(section_id)
            
            # Detect conflicts
            conflicts = self.conflict_detector._detect_section_conflicts(
                section_id, 
                current_situation['pending_schedules']
            )
            
            # Generate decision recommendations
            decisions = self._generate_decisions(section, current_situation, conflicts, disruption_data)
            
            return {
                "section_id": section_id,
                "timestamp": datetime.now().isoformat(),
                "current_situation": current_situation,
                "detected_conflicts": len(conflicts),
                "decisions": decisions,
                "auto_executable": self._can_auto_execute(decisions)
            }
            
        except Exception as e:
            logger.error(f"Error in decision making for section {section_id}: {str(e)}")
            return {"error": f"Decision engine error: {str(e)}"}
    
    def _assess_current_situation(self, section_id: int) -> Dict:
        """Assess current operational situation in a section"""
        current_time = datetime.now()
        
        # Get trains currently in section
        current_trains = Train.query.filter_by(
            current_section_id=section_id,
            status=TrainStatus.RUNNING
        ).all()
        
        # Get pending schedules
        pending_schedules = Schedule.query.filter(
            Schedule.section_id == section_id,
            Schedule.scheduled_arrival >= current_time,
            Schedule.scheduled_arrival <= current_time + timedelta(hours=2),
            Schedule.status.in_(['PENDING', 'CONFIRMED'])
        ).order_by(Schedule.scheduled_arrival).all()
        
        # Get delayed trains
        delayed_trains = [t for t in current_trains if t.current_delay > 0]
        
        return {
            "current_occupancy": len(current_trains),
            "pending_schedules": pending_schedules,
            "delayed_trains_count": len(delayed_trains),
            "next_arrival": pending_schedules[0].scheduled_arrival.isoformat() if pending_schedules else None,
            "section_utilization": len(current_trains) / Section.query.get(section_id).max_trains
        }
    
    def _generate_decisions(self, section: Section, situation: Dict, conflicts: List, disruption_data: Dict = None) -> List[Dict]:
        """Generate specific decisions based on current situation"""
        decisions = []
        
        # Handle conflicts
        for conflict in conflicts:
            conflict_decision = self._resolve_conflict_decision(conflict)
            decisions.append(conflict_decision)
        
        # Handle capacity management
        if situation["current_occupancy"] >= section.max_trains:
            capacity_decision = self._manage_capacity_decision(section, situation)
            decisions.append(capacity_decision)
        
        # Handle disruptions
        if disruption_data:
            disruption_decisions = self._handle_disruption_decisions(section, situation, disruption_data)
            decisions.extend(disruption_decisions)
        
        # Optimization recommendations
        if situation["pending_schedules"]:
            optimization_decision = self._optimize_scheduling_decision(section.id, situation["pending_schedules"])
            decisions.append(optimization_decision)
        
        return decisions
    
    def _resolve_conflict_decision(self, conflict: Dict) -> Dict:
        """Generate decision for resolving a conflict"""
        if conflict['type'] == 'TIMING':
            return {
                "decision_type": "CONFLICT_RESOLUTION",
                "action": "DELAY_TRAIN",
                "affected_train": conflict['secondary_schedule']['train_number'],
                "delay_minutes": abs(conflict['conflict_details']['time_gap_minutes']) + 5,
                "reason": f"Timing conflict with {conflict['primary_schedule']['train_number']}",
                "priority": "HIGH",
                "auto_executable": True,
                "estimated_impact": {
                    "delay_cost": abs(conflict['conflict_details']['time_gap_minutes']) + 5,
                    "affected_passengers": 150  # Estimated
                }
            }
        
        return {"decision_type": "MANUAL_REVIEW", "reason": "Complex conflict requiring manual intervention"}
    
    def _manage_capacity_decision(self, section: Section, situation: Dict) -> Dict:
        """Generate capacity management decisions"""
        return {
            "decision_type": "CAPACITY_ALERT",
            "action": "MONITOR_CLOSELY",
            "current_utilization": situation["section_utilization"],
            "recommendation": "Prepare for potential holds or rerouting",
            "priority": "MEDIUM",
            "auto_executable": False
        }
    
    def _handle_disruption_decisions(self, section: Section, situation: Dict, disruption_data: Dict) -> List[Dict]:
        """Handle disruption-specific decisions"""
        decisions = []
        disruption_type = disruption_data.get('type', 'UNKNOWN')
        
        if disruption_type == 'BREAKDOWN':
            decisions.append({
                "decision_type": "EMERGENCY_RESPONSE",
                "action": "HALT_SECTION_TRAFFIC",
                "reason": f"Train breakdown in section {section.section_code}",
                "priority": "CRITICAL",
                "auto_executable": True
            })
        
        return decisions
    
    def _optimize_scheduling_decision(self, section_id: int, pending_schedules: List[Schedule]) -> Dict:
        """Generate optimization recommendations"""
        if len(pending_schedules) < 2:
            return {
                "decision_type": "NO_OPTIMIZATION_NEEDED",
                "reason": "Insufficient schedules for optimization"
            }
        
        return {
            "decision_type": "SCHEDULE_OPTIMIZATION",
            "action": "OPTIMIZE_SEQUENCE",
            "affected_trains": len(pending_schedules),
            "priority": "HIGH",
            "auto_executable": True
        }
    
    def _can_auto_execute(self, decisions: List[Dict]) -> bool:
        """Check if all decisions can be auto-executed"""
        return all(decision.get('auto_executable', False) for decision in decisions)
