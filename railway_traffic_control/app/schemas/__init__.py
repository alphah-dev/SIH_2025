from flask_marshmallow import Marshmallow

ma = Marshmallow()

def init_ma(app):
    """Initialize Marshmallow with app context"""
    ma.init_app(app)
