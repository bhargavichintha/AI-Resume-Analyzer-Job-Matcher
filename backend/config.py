"""
Configuration settings for the AI Resume Analyzer application.
Loads settings from environment variables and provides defaults.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class with default settings."""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('FLASK_DEBUG', False) == 'True'
    
    # API Configuration
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    API_MODEL = os.getenv('API_MODEL', 'gemini-pro')
    
    # Database Configuration
    DB_PATH = os.getenv('DB_PATH', './analysis.db')
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', './uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16777216))  # 16MB
    
    # Application Settings
    MIN_SCORE_THRESHOLD = int(os.getenv('MIN_SCORE_THRESHOLD', 40))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Server Configuration
    SERVER_HOST = os.getenv('SERVER_HOST', '0.0.0.0')
    SERVER_PORT = int(os.getenv('SERVER_PORT', 5000))
    
    # File handling
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
    
    # CORS settings
    CORS_ORIGINS = ['http://localhost:5000', 'http://127.0.0.1:5000', 'http://localhost:3000']


class DevelopmentConfig(Config):
    """Development configuration - enables debug mode and detailed logging."""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration - secure defaults, no debug mode."""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing configuration - uses in-memory database."""
    TESTING = True
    DB_PATH = ':memory:'
    DEBUG = True


def get_config():
    """Get appropriate config class based on environment."""
    env = os.getenv('FLASK_ENV', 'development').lower()
    
    if env == 'production':
        return ProductionConfig()
    elif env == 'testing':
        return TestingConfig()
    else:
        return DevelopmentConfig()


# Create config instance
config = get_config()
