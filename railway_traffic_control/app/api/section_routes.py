from flask import request, jsonify
from flask_restful import Resource, Api
from marshmallow import ValidationError
from app.models.section import Section, SectionType, SignalType
from app.schemas.section_schema import section_schema, sections_schema, section_create_schema
from app.utils.database import db

class SectionListResource(Resource):
    def get(self):
        """Get all sections"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 50, type=int), 100)
            
            sections_paginated = Section.query.paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'sections': sections_schema.dump(sections_paginated.items),
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': sections_paginated.total,
                    'pages': sections_paginated.pages
                }
            }, 200
        except Exception as e:
            return {'error': f'Server error: {str(e)}'}, 500
    
    def post(self):
        """Create a new section"""
        try:
            json_data = request.get_json()
            if not json_data:
                return {'error': 'No input data provided'}, 400
            
            data = section_create_schema.load(json_data)
            
            existing_section = Section.query.filter_by(section_code=data['section_code']).first()
            if existing_section:
                return {'error': 'Section code already exists'}, 409
            
            section = Section(
                section_code=data['section_code'],
                name=data['name'],
                section_type=SectionType(data['section_type']),
                signal_type=SignalType(data['signal_type']),
                length=data['length'],
                max_speed_limit=data.get('max_speed_limit', 120),
                max_trains=data.get('max_trains', 3),
                min_headway=data.get('min_headway', 5),
                from_station=data['from_station'],
                to_station=data['to_station']
            )
            
            db.session.add(section)
            db.session.commit()
            
            return section_schema.dump(section), 201
            
        except ValidationError as e:
            return {'error': 'Validation error', 'messages': e.messages}, 400
        except Exception as e:
            db.session.rollback()
            return {'error': f'Failed to create section: {str(e)}'}, 500

class SectionResource(Resource):
    def get(self, section_id):
        """Get a specific section"""
        try:
            section = Section.query.get_or_404(section_id)
            return section_schema.dump(section), 200
        except Exception as e:
            return {'error': f'Section not found: {str(e)}'}, 404

def register_section_routes(api: Api):
    api.add_resource(SectionListResource, '/api/sections')
    api.add_resource(SectionResource, '/api/sections/<int:section_id>')
