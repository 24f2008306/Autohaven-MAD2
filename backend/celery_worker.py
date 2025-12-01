from app import create_app
from extensions import celery_app
from config import Config

# Create an app instance
app = create_app()

# Explicitly update Celery config here to ensure the worker picks it up
celery_app.conf.update(
    broker_url=Config.CELERY_BROKER_URL,
    result_backend=Config.CELERY_RESULT_BACKEND,
    timezone='Asia/Kolkata', # Set to user's timezone or UTC
    beat_schedule={
        'daily-reminder-every-evening': {
            'task': 'tasks.send_daily_reminder',
            'schedule': 18 * 60 * 60, # Run at 6 PM daily (This is a simplified interval, crontab is better)
            # For crontab: 'schedule': crontab(hour=18, minute=0)
        },
        'monthly-report-1st-of-month': {
            'task': 'tasks.send_monthly_report',
            'schedule': 2592000, # Approx 30 days (Placeholder for crontab)
            # For crontab: 'schedule': crontab(0, 0, day_of_month='1')
        }
    }
)

# Import crontab for better scheduling
from celery.schedules import crontab
celery_app.conf.beat_schedule = {
    'daily-reminder-every-evening': {
        'task': 'tasks.send_daily_reminder',
        'schedule': crontab(hour=18, minute=0), # 6:00 PM Daily
    },
    'monthly-report-1st-of-month': {
        'task': 'tasks.send_monthly_report',
        'schedule': crontab(0, 0, day_of_month='1'), # Midnight on 1st of month
    },
}

# Push the application context so that Celery tasks have access to the app's configuration and extensions
app.app_context().push()

# To run: celery -A celery_worker.celery_app worker --loglevel=info --pool=solo