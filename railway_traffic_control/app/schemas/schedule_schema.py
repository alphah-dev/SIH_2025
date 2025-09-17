from marshmallow import Schema, fields, validate, validates_schema, ValidationError
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from app.models.schedule import Schedule, ScheduleStatus
from datetime import datetime

class ScheduleSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Schedule
        load_instance = True
    
    train_id = fields.Int(required=True)
    route_id = fields.Int(required=True)
    section_id = fields.Int(required=True)
    
    scheduled_date = fields.Date(required=True)
    scheduled_arrival = fields.DateTime(required=True)
    scheduled_departure = fields.DateTime(required=True)
    
    actual_arrival = fields.DateTime(allow_none=True)
    actual_departure = fields.DateTime(allow_none=True)
    
    status = fields.Enum(ScheduleStatus, missing=ScheduleStatus.PENDING)
    delay_minutes = fields.Int(validate=validate.Range(min=0), missing=0)
    
    @validates_schema
    def validate_schedule_times(self, data, **kwargs):
        if 'scheduled_arrival' in data and 'scheduled_departure' in data:
            if data['scheduled_departure'] <= data['scheduled_arrival']:
                raise ValidationError('Departure time must be after arrival time')

class ScheduleCreateSchema(Schema):
    train_id = fields.Int(required=True)
    route_id = fields.Int(required=True)
    section_id = fields.Int(required=True)
    scheduled_date = fields.Date(required=True)
    scheduled_arrival = fields.DateTime(required=True)
    scheduled_departure = fields.DateTime(required=True)

# Schema instances
schedule_schema = ScheduleSchema()
schedules_schema = ScheduleSchema(many=True)
schedule_create_schema = ScheduleCreateSchema()
