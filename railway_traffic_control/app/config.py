import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'railway-traffic-control-2025'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///railway_control.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Optimization parameters
    MAX_TRAINS_PER_SECTION = 10
    OPTIMIZATION_TIME_WINDOW = 3600  # 1 hour in seconds
    MIN_TRAIN_SEPARATION = 300  # 5 minutes in seconds
    
    # Performance thresholds
    MAX_DELAY_MINUTES = 30
    TARGET_PUNCTUALITY = 0.85  # 85%
    
    # API Rate limiting
    RATELIMIT_DEFAULT = "1000 per hour"

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
