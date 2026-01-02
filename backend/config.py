"""
Local Connect+ Configuration
"""

import os
from pathlib import Path


class Config:
    """Base configuration."""
    
    # App settings
    APP_NAME = "Local Connect+"
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    
    # Database - SQLite fallback for easy testing
    DATABASE_TYPE = os.getenv('DATABASE_TYPE', 'sqlite')  # 'mysql' or 'sqlite'
    
    # MySQL settings
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'local_connect')
    
    # SQLite settings (fallback)
    SQLITE_PATH = Path(__file__).parent / 'database' / 'local_connect.db'
    
    # ML Model settings
    ML_MODEL_PATH = Path(__file__).parent / 'models' / 'trained'
    
    # API settings
    API_PREFIX = '/api'
    CORS_ORIGINS = ['*']
    
    # Pagination
    DEFAULT_PAGE_SIZE = 12
    MAX_PAGE_SIZE = 50


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    DATABASE_TYPE = 'sqlite'  # Use SQLite for easy development


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    DATABASE_TYPE = 'mysql'


# Config selector
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get current configuration."""
    env = os.getenv('FLASK_ENV', 'development')
    return config.get(env, config['default'])()
