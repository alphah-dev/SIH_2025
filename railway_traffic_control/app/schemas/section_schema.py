from marshmallow import Schema, fields, validate
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from app.models.section import Section, SectionType, SignalType

class SectionSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Section
        load_instance = True
    
    section_code = fields.Str(required=True, validate=validate.Length(min=3, max=20))
    name = fields.Str(required=True, validate=validate.Length(min=5, max=100))
    section_type = fields.Enum(SectionType, required=True)
    signal_type = fields.Enum(SignalType, required=True)
    
    length = fields.Float(required=True, validate=validate.Range(min=0.1, max=500))
    max_speed_limit = fields.Int(validate=validate.Range(min=20, max=200), missing=120)
    max_trains = fields.Int(validate=validate.Range(min=1, max=20), missing=3)
    min_headway = fields.Int(validate=validate.Range(min=1, max=30), missing=5)
    
    from_station = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    to_station = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    
    # Computed fields
    current_occupancy = fields.Method("get_current_occupancy", dump_only=True)
    is_available = fields.Method("get_is_available", dump_only=True)
    
    def get_current_occupancy(self, obj):
        return obj.get_current_occupancy()
    
    def get_is_available(self, obj):
        return obj.is_available()

class SectionCreateSchema(Schema):
    section_code = fields.Str(required=True, validate=validate.Length(min=3, max=20))
    name = fields.Str(required=True, validate=validate.Length(min=5, max=100))
    section_type = fields.Str(required=True, validate=validate.OneOf([t.value for t in SectionType]))
    signal_type = fields.Str(required=True, validate=validate.OneOf([s.value for s in SignalType]))
    length = fields.Float(required=True, validate=validate.Range(min=0.1, max=500))
    max_speed_limit = fields.Int(validate=validate.Range(min=20, max=200), missing=120)
    max_trains = fields.Int(validate=validate.Range(min=1, max=20), missing=3)
    min_headway = fields.Int(validate=validate.Range(min=1, max=30), missing=5)
    from_station = fields.Str(required=True, validate=validate.Length(min=3, max=100))
    to_station = fields.Str(required=True, validate=validate.Length(min=3, max=100))

# Schema instances
section_schema = SectionSchema()
sections_schema = SectionSchema(many=True)
section_create_schema = SectionCreateSchema()
