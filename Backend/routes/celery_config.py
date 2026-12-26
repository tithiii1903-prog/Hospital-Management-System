from celery import Celery
from celery.schedules import crontab


def make_celery(app):
    broker_url     = app.config.get('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')
    result_backend = app.config.get('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0')

    celery = Celery(
        app.import_name,
        broker=broker_url,
        backend=result_backend,
        include = ['tasks']  
    )

    celery.conf.update(
        broker_url=broker_url,
        result_backend=result_backend,
        timezone='Asia/Kolkata',
        worker_pool='solo', 
    )        
    

    celery.conf.beat_schedule = {
        'daily-appointment-reminder': {
            'task': 'tasks.send_daily_reminders',
            'schedule': crontab(hour=8, minute=0),
        },
        'monthly-doctor-report': {
            'task': 'tasks.send_monthly_reports',
            'schedule': crontab(day_of_month=1, hour=7, minute=0),
        },
    }


    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    return celery