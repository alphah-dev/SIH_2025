from flask import request, jsonify
from flask_restful import Resource, Api
from marshmallow import ValidationError
from datetime import datetime, timedelta, date
from app.models.schedule import Schedule, ScheduleStatus
from app.models.train import Train
from app.models.section import Section
from app.models.route import Route
from app.schemas.schedule_schema import schedule_schema, schedules_schema, schedule_create_schema
from app.utils.database import db

class ScheduleListResource(Resource):
    def get(self):
        """Get schedules with filtering options"""
        try:
            section_id = request.args.get('section_id', type=int)
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 50, type=int), 100)
            
            query = Schedule.query
            
            if section_id:
                query = query.filter(Schedule.section_id == section_id)
            
            query = query.order_by(Schedule.scheduled_arrival)
            
            schedules_paginated = query.paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'schedules': schedules_schema.dump(schedules_paginated.items),
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': schedules_paginated.total,
                    'pages': schedules_paginated.pages
                }
            }, 200
        except Exception as e:
            return {'error': f'Server error: {str(e)}'}, 500

def register_schedule_routes(api: Api):
    api.add_resource(ScheduleListResource, '/api/schedules')
