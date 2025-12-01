import os
from dotenv import load_dotenv

load_dotenv()
class Config:

    # General Config
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_key')
    DEBUG = True

    # Database Config (SQLite as per requirements)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///autohaven.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT Config
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'super-secret-jwt-key')

    # Redis & Celery Config
    # FIX: Use 127.0.0.1 to avoid Windows localhost IPv6 issues
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = "redis://127.0.0.1:6379/0"
    CELERY_BROKER_URL = "redis://127.0.0.1:6379/1"
    CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/2"

    # SMTP Config
    SMTP_SERVER = os.environ.get('SMTP_SERVER', 'localhost')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 1025)) # Default to Mailhog/Debugging port
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
    SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'noreply@autohaven.com')