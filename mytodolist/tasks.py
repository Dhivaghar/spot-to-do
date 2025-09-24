# from celery import shared_task
# from django.utils.timezone import now, localtime, make_aware
# from datetime import datetime, timedelta
# from mytodolist.models import Task
# from django.contrib.auth.models import User
# from django.core.mail import send_mail
# from django.conf import settings
# import logging

# logger = logging.getLogger(__name__)

# @shared_task
# def send_reminder_emails(task_id=None):
#     if task_id is None:
#         logger.error("send_reminder_emails called without a task_id")
#         return

#     logger.info(f"send_reminder_emails called with task_id: {task_id}")
#     try:
#         task = Task.objects.get(id=task_id)
#     except Task.DoesNotExist:
#         logger.error(f"Task with id {task_id} does not exist")
#         return
    
#     #2-05-2025 updated
#     if task.is_completed:
#         logger.info(f"Task {task_id} is already completed. No reminder sent.")
#         return
    
#     system_time = datetime.now()  # System time
#     server_time = localtime(now())  # Server time (Django timezone)

#     # Print the times for debugging
#     logger.info(f"System Time (from the system): {system_time}")
#     logger.info(f"Server Time (from Django timezone): {server_time}")

#     current_time = localtime(now())
#     reminder_time = datetime.combine(task.reminder_date, task.reminder_time)
#     reminder_time = make_aware(reminder_time, timezone=current_time.tzinfo)

#     if reminder_time <= current_time:  # Only send reminder if it's the correct time
#         user = User.objects.get(id=task.user_id)
        
#         try:
#             send_mail(
#                 subject=f"Reminder: {task.name}",
#                 message=f"Hi {user.first_name},\n\nThis is a reminder for your task: {task.name}.\nDescription: {task.description}",
#                 from_email=settings.EMAIL_HOST_USER,
#                 recipient_list=[user.username],
#             )
#             logger.info(f"Successfully sent mail to {user.username}")
#         except Exception as e:
#             logger.error(f"Failed to send email to {user.username}: {e}")

#     #2-05-2025 updated
#     if task.recurrence == "Daily":
#         task.reminder_date += timedelta(days=1)
#     elif task.recurrence == "Weekly":
#         task.reminder_date += timedelta(days=7)
#     elif task.recurrence == "Monthly":
#         task.reminder_date += timedelta(days=30)  # Approximation
#     elif task.recurrence == "Yearly":
#         task.reminder_date += timedelta(days=365)  # Approximation
#     task.save()


# updated on 22-05-25

from celery import shared_task
from django.utils.timezone import now, localtime, make_aware
from datetime import datetime, timedelta
from mytodolist.models import Task, UserDevice
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from pyfcm import FCMNotification
import logging

logger = logging.getLogger(__name__)

@shared_task
def send_reminder_emails(task_id=None):
    if task_id is None:
        logger.error("send_reminder_emails called without a task_id")
        return

    logger.info(f"send_reminder_emails called with task_id: {task_id}")
    try:
        task = Task.objects.get(id=task_id)
    except Task.DoesNotExist:
        logger.error(f"Task with id {task_id} does not exist")
        return
    
    if task.is_completed:
        logger.info(f"Task {task_id} is already completed. No reminder sent.")
        return
    
    current_time = localtime(now())
    reminder_time = datetime.combine(task.reminder_date, task.reminder_time)
    reminder_time = make_aware(reminder_time, timezone=current_time.tzinfo)

    if reminder_time <= current_time:  # Only send reminder if it's the correct time
        user = User.objects.get(id=task.user_id)
        message = f"Hi {user.first_name}, this is a reminder for your task: {task.name}. Description: {task.description}"

        # Send Email
        try:
            send_mail(
                subject=f"Reminder: {task.name}",
                message=message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.username],
            )
            logger.info(f"Successfully sent mail to {user.username}")
        except Exception as e:
            logger.error(f"Failed to send email to {user.username}: {e}")

        # Send FCM Notification
        try:
            user_device = UserDevice.objects.get(user=user)
            push_service = FCMNotification(api_key="YOUR_FCM_SERVER_KEY")
            result = push_service.notify_single_device(
                registration_id=user_device.device_token,
                message_title=f"Reminder: {task.name}",
                message_body=message,
                data_message={"task_id": task.id, "speak": message}
            )
            logger.info(f"FCM notification sent to {user.username}: {result}")
        except UserDevice.DoesNotExist:
            logger.warning(f"No device token for user {user.username}")
        except Exception as e:
            logger.error(f"Failed to send FCM notification: {e}")

    # Handle recurrence
    if task.recurrence == "Daily":
        task.reminder_date += timedelta(days=1)
    elif task.recurrence == "Weekly":
        task.reminder_date += timedelta(days=7)
    elif task.recurrence == "Monthly":
        task.reminder_date += timedelta(days=30)  # Approximation
    elif task.recurrence == "Yearly":
        task.reminder_date += timedelta(days=365)  # Approximation
    task.save()