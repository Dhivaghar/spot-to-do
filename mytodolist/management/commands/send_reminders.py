from django.core.management.base import BaseCommand
from django.utils.timezone import now, localtime, make_aware
from datetime import timedelta, datetime
from mytodolist.models import Task
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings

class Command(BaseCommand):
    help = "Send reminder emails for tasks due in the future"

    def handle(self, *args, **kwargs):
        current_time = localtime(now())
        print(f"Current Time: {current_time}")
        print(f"Current Date: {current_time.date()}")

        # Find tasks with reminder date and time in the future
        tasks_due = Task.objects.filter(
            reminder_date__gte=current_time.date()  # Tasks for today or later
        )

        print(f"Total Tasks Due: {tasks_due.count()}")

        for task in tasks_due:
            reminder_time = task.reminder_time
            task_time = datetime.combine(current_time.date(), reminder_time)
            task_time = make_aware(task_time, timezone=current_time.tzinfo)  # Convert to aware time

            print(f"Task: {task.name}, Reminder Time: {task_time}")

            time_difference = task_time - current_time
            print(f"Time Difference for Task {task.name}: {time_difference}")

            if time_difference > timedelta(0):  # Reminder time is in the future
                user = User.objects.get(id=task.user_id)

                # If the reminder time is within the threshold (5 minutes before)
                if time_difference <= timedelta(minutes=5):
                    try:
                        send_mail(
                            subject=f"Reminder: {task.name}",
                            message=f"Hi {user.first_name},\n\nThis is a reminder for your task: {task.name}.\nDescription: {task.description}",
                            from_email=settings.EMAIL_HOST_USER,
                            recipient_list=[user.username],
                        )
                        self.stdout.write(self.style.SUCCESS(f"Reminder email sent to {user.username} for task {task.name}"))
                    except Exception as e:
                        self.stderr.write(f"Failed to send email to {user.username}: {e}")
                else:
                    self.stdout.write(f"Reminder for task {task.name} is not due yet (in {time_difference}).")
