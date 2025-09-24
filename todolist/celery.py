from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from datetime import timedelta, datetime


# Set default Django settings module for Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todolist.settings')  # Replace 'myproject' with your project name
app = Celery('todolist')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()




# Read Celery settings from Django's settings.py

# Discover tasks.py in all installed apps


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

@app.task
def schedule_reminders():
    from mytodolist.models import Task
    from mytodolist.tasks import send_reminder_emails
    
    today = datetime.now().date()  # Get today's date (no time)
    
    # Fetch all tasks with a reminder date that is today or in the future
    tasks_with_reminder = Task.objects.filter(reminder_date__gte=today)

    for task in tasks_with_reminder:
        # Pass each task to the reminder email task
        send_reminder_emails.apply_async(args=[task.id], countdown=60)

# Periodic task that calls schedule_reminders every minute
app.conf.beat_schedule = {
    'send-reminder-emails-every-minute': {
        'task': 'mytodolist.celery.schedule_reminders',  # Update with the correct path to your schedule_reminders task
        'schedule': timedelta(seconds=60),  # Every 1 minute
    },
}
