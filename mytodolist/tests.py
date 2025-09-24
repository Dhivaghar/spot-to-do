# from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.contrib.auth.models import User
from .models import Task

class TaskModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')

    def test_create_task(self):
        task = Task.objects.create(
            name='Test Task',
            description='Testing task creation',
            user=self.user,
            reminder_date='2025-05-12',
            reminder_time='10:00:00'
        )
        self.assertEqual(task.name, 'Test Task')
        self.assertEqual(task.user.username, 'testuser')
