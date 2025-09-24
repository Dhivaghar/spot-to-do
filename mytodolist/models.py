from django.db import models
from django.contrib.auth.models import User, AbstractUser
from django.utils.timezone import now
# from django.conf import settings

# Create your models here.


    # def __str__(self):
    #     return self.name + " " + self.user_name
    
class Task(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=[('Low', 'Low'), ('Medium', 'Medium'), ('High', 'High')], default='Low')
    category = models.CharField(max_length=50, blank=True, null=True)
    reminder_date = models.DateField(blank=True, null=True)
    reminder_time = models.TimeField(blank=True, null=True)

    #02-05-2025 updated
    is_completed = models.BooleanField(default=False)  # New field for task completion
    recurrence = models.CharField(
        max_length=20,
        choices=[('None', 'None'), ('Daily', 'Daily'), ('Weekly', 'Weekly'), ('Monthly', 'Monthly'), ('Yearly', 'Yearly')],
        default='None'
    )

class Reminder(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    time = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)



# updated on 22-05-25

class UserDevice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='devices')
    device_token = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.device_token}"

