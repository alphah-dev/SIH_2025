from flask import request, jsonify
from flask_restful import Resource, Api
from datetime import datetime, timedelta
from app.services.optimization_service import OptimizationService
from app.services.conflict_detection import ConflictDetectionService
from app.services.decision_engine import DecisionEngine
from app.models.section import Section

class OptimizeScheduleResource(Resource):
    def __init__(self):
        self.optimizer = OptimizationService()
    
    def post(self, section_id):
        """Optimize scheduling for a specific section"""
        try:
            section = Section.query.get_or_404(section_id)
            json_data = request.get_json() or {}
            
            time_window = json_data.get('time_window_hours', 2) * 3600
            
            result = self.optimizer.optimize_section_scheduling(section_id, time_window)
            
            return result, 200
            
        except Exception as e:
            return {'error': f'Optimization failed: {str(e)}'}, 500

class ConflictDetectionResource(Resource):
    def __init__(self):
        self.conflict_detector = ConflictDetectionService()
    
    def get(self):
        """Detect conflicts across all sections"""
        try:
            time_window = request.args.get('time_window_hours', 24, type=int)
            conflicts = self.conflict_detector.detect_all_conflicts(time_window)
            
            return {
                'conflicts_detected': len(conflicts),
                'conflicts': conflicts,
                'detection_time': datetime.now().isoformat()
            }, 200
            
        except Exception as e:
            return {'error': f'Conflict detection failed: {str(e)}'}, 500

class DecisionEngineResource(Resource):
    def __init__(self):
        self.decision_engine = DecisionEngine()
    
    def post(self, section_id):
        """Get real-time decisions for a section"""
        try:
            json_data = request.get_json() or {}
            disruption_data = json_data.get('disruption')
            
            decisions = self.decision_engine.make_real_time_decision(section_id, disruption_data)
            
            return decisions, 200
            
        except Exception as e:
            return {'error': f'Decision engine failed: {str(e)}'}, 500

def register_optimization_routes(api: Api):
    api.add_resource(OptimizeScheduleResource, '/api/sections/<int:section_id>/optimize')
    api.add_resource(ConflictDetectionResource, '/api/conflicts')
    api.add_resource(DecisionEngineResource, '/api/sections/<int:section_id>/decisions')
