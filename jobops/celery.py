import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobops.settings')

app = Celery('jobops')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat schedule for periodic tasks
app.conf.beat_schedule = {
    'check-overdue-jobs': {
        'task': 'jobs.tasks.check_overdue_jobs',
        'schedule': 300.0,  # Run every 5 minutes
    },
    'update-equipment-maintenance': {
        'task': 'equipment.tasks.update_equipment_maintenance',
        'schedule': 3600.0,  # Run every hour
    },
}

app.conf.timezone = 'UTC'


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
