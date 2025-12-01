from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_restful import Api
from flask_caching import Cache
from celery import Celery

# Initialize Database
db = SQLAlchemy()

# Initialize JWT Manager
jwt = JWTManager()

# Initialize API (Flask-RESTful)
api = Api()

# Initialize Cache (Redis)
cache = Cache()

# Initialize Celery (Unconfigured initially)
celery_app = Celery()

def init_celery(app):
    """
    Updates the global celery_app instance with config from the Flask app.
    """
    celery_app.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
        timezone='UTC'
    )
    
    class ContextTask(celery_app.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app.Task = ContextTask
    return celery_app