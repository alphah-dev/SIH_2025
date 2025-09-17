from flask import request, jsonify
from flask_restful import Resource, Api
from marshmallow import ValidationError
from app.models.train import Train, TrainType, TrainPriority, TrainStatus
from app.schemas.train_schema import train_schema, trains_schema, train_create_schema
from app.utils.database import db

class TrainListResource(Resource):
    def get(self):
        """Get all trains with optional filtering"""
        try:
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 50, type=int), 100)
            
            trains_paginated = Train.query.paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'trains': trains_schema.dump(trains_paginated.items),
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': trains_paginated.total,
                    'pages': trains_paginated.pages
                }
            }, 200
        except Exception as e:
            return {'error': f'Server error: {str(e)}'}, 500
    
    def post(self):
        """Create a new train"""
        try:
            json_data = request.get_json()
            if not json_data:
                return {'error': 'No input data provided'}, 400
            
            data = train_create_schema.load(json_data)
            
            existing_train = Train.query.filter_by(train_number=data['train_number']).first()
            if existing_train:
                return {'error': 'Train number already exists'}, 409
            
            train = Train(
                train_number=data['train_number'],
                name=data['name'],
                train_type=TrainType(data['train_type']),
                priority=TrainPriority(data['priority']),
                max_speed=data.get('max_speed', 120),
                length=data.get('length', 500.0),
                weight=data.get('weight', 1000.0)
            )
            
            db.session.add(train)
            db.session.commit()
            
            return train_schema.dump(train), 201
            
        except ValidationError as e:
            return {'error': 'Validation error', 'messages': e.messages}, 400
        except Exception as e:
            db.session.rollback()
            return {'error': f'Failed to create train: {str(e)}'}, 500

class TrainResource(Resource):
    def get(self, train_id):
        """Get a specific train by ID"""
        try:
            train = Train.query.get_or_404(train_id)
            return train_schema.dump(train), 200
        except Exception as e:
            return {'error': f'Train not found: {str(e)}'}, 404

def register_train_routes(api: Api):
    api.add_resource(TrainListResource, '/api/trains')
    api.add_resource(TrainResource, '/api/trains/<int:train_id>')
