from marshmallow import Schema, fields, validate
from app.models.train import Train, TrainType, TrainPriority, TrainStatus

class TrainSchema(Schema):
    id = fields.Int(dump_only=True)
    train_number = fields.Str(required=True, validate=validate.Length(min=3, max=20))
    name = fields.Str(required=True, validate=validate.Length(min=5, max=100))
    train_type = fields.Str(required=True)
    priority = fields.Str(required=True)
    status = fields.Str()
    
    max_speed = fields.Int(validate=validate.Range(min=40, max=200))
    length = fields.Float(validate=validate.Range(min=100, max=2000))
    weight = fields.Float(validate=validate.Range(min=100, max=5000))
    
    current_delay = fields.Int(validate=validate.Range(min=0))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

class TrainCreateSchema(Schema):
    train_number = fields.Str(required=True, validate=validate.Length(min=3, max=20))
    name = fields.Str(required=True, validate=validate.Length(min=5, max=100))
    train_type = fields.Str(required=True, validate=validate.OneOf([t.value for t in TrainType]))
    priority = fields.Str(required=True, validate=validate.OneOf([p.value for p in TrainPriority]))
    max_speed = fields.Int(validate=validate.Range(min=40, max=200), missing=120)
    length = fields.Float(validate=validate.Range(min=100, max=2000), missing=500.0)
    weight = fields.Float(validate=validate.Range(min=100, max=5000), missing=1000.0)

# Schema instances
train_schema = TrainSchema()
trains_schema = TrainSchema(many=True)
train_create_schema = TrainCreateSchema()
