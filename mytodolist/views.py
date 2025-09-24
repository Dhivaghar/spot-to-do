from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import *
from .forms import *
from django.contrib.auth.decorators import login_required
from django.utils.timezone import now, make_aware, localtime
from django.db.models import ObjectDoesNotExist
from .tasks import *
from django.core.mail import send_mail
from django.conf import settings
from datetime import datetime
from django.utils import timezone


# Create your views here.
data = {
    'name' : 'Dhivaghar',
    'role' : 'student',
    'numbers' : [1,2,3,4,5],
}


# def UsersAdd(request):
#     data = {
#         'users_form' : Users_Form()
#     }

#     if request.method == "POST":
#         user_form = Users_Form(request.POST)

#         if user_form.is_valid():
#             user_form.save()

#     return render(request, 'users_add.html', data)

# def UsersList(request):
#     data = {
#         'users_list' : Users.objects.all()
#     }
#     return render(request, 'users_list.html', data)

# def DeleteUssers(request, id):
#     selected_user = Users.objects.get(id = id)

#     selected_user.delete()

#     return redirect('/mytodolist/users/')

# def UpdateUser(request, id):
#     selected_user = Users.objects.get(id = id)

#     data = {
#         'users_form' : Users_Form(instance=selected_user)
#     }

#     if request.method == "POST":
#         user_form = Users_Form(request.POST, instance=selected_user)

#         if user_form.is_valid():
#             user_form.save()
#             return redirect('/mytodolist/users/')

#     return render(request, 'users_add.html', data)

def MainPage(request):
    return render(request, 'to-do-list/main page.html')

def LoginPage(request):

    if request.user.is_authenticated:
        return redirect('/')

    data = {
        'error': ''
    }
    if request.method == 'POST':
        user = authenticate(username = request.POST['username'], password = request.POST['password'])
        print(user)
        if user is not None:
            login(request, user)
            return redirect('/')
        else:
            data1 = {
                'error': 'Invalid email or password'
            }
            return render(request, 'to-do-list/main page.html', data1)
    return render(request, 'to-do-list/main page.html', data)

def LogoutUser(request):
    logout(request)
    return redirect('/')

def send_welcome_email(user_email):
    subject = 'Welcome to spot-to-do!'
    message = 'Thank you for signing up on our website.'
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [user_email]
    recipient_list = [user_email]

    send_mail(subject, message, from_email, recipient_list)

def SignUpPage(request):
    data = {
        'error': ''
    }

    if request.method == 'POST':

        user_check = User.objects.filter(username = request.POST['username'])
        if len(user_check) > 0:
            data1 = {
                'error': 'Email already exist'
            }
            return render(request, 'to-do-list/main page.html', data1)
        else:
            new_user = User(first_name = request.POST['firstname'], username = request.POST['username'])
            new_user.set_password(request.POST['password'])
            new_user.save()

            email = request.POST['username']
            send_welcome_email(email)
            return redirect('/login/') 
        
    return render(request, 'to-do-list/main page.html', data)


# 1. Create and Manage Tasks
@login_required(login_url='/login/')
def manage_tasks(request):
    if request.method == "POST":
        task_name = request.POST.get("task_name")
        task_description = request.POST.get("task_description")

        #2-05-2025 updated
        recurrence = request.POST.get("recurrence")

        Task.objects.create(user=request.user, name=task_name, description=task_description, recurrence=recurrence)
        return redirect("manage_tasks")
    tasks = Task.objects.filter(user=request.user)
    return render(request, "to-do-list/manage_tasks.html", {"tasks": tasks})

@login_required(login_url='/login/')
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == "POST":
        task.name = request.POST.get("task_name")
        task.description = request.POST.get("task_description")

        #2-05-2025 updated
        task.recurrence = request.POST.get("recurrence")
        task.is_completed = 'is_completed' in request.POST

        task.save()
        return redirect("manage_tasks")
    return render(request, "to-do-list/edit_task.html", {"task": task})

@login_required(login_url='/login/')
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    return redirect("manage_tasks")

# 2. Set Priorities
@login_required(login_url='/login/')
def set_priorities(request):
    if request.method == "POST":
        task_id = request.POST.get("task_id")
        priority = request.POST.get("priority")
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.priority = priority
        task.save()
        return redirect("set_priorities")
    tasks = Task.objects.filter(user=request.user)
    return render(request, "to-do-list/set_priorities.html", {"tasks": tasks})

# 3. Reminders
@login_required(login_url='/login/')
def reminders(request):
    #if request.method == "POST":
        #task_id = request.POST.get("task_id")
        #reminder_time = request.POST.get("reminder_time")  # Assume input format is 'YYYY-MM-DD HH:MM:SS'
        #task = get_object_or_404(Task, id=task_id, user=request.user)
        #reminder = Reminder.objects.create(task=task, time=reminder_time)

        # Schedule the email reminder
    #send_reminder_emails.apply_async()
            # args=[request.user.email, f"Reminder: {task.title}", f"Don't forget your task: {task.title}!"],
            # eta=reminder.time  # Schedule the task for the reminder time
        

    

    tasks = Task.objects.filter(user=request.user)
    context = {
        'tasks': tasks,
        # 'today': localtime(now()).date(),
        # 'now': localtime(now()).time(),
    }
    #reminders = Reminder.objects.filter(task__user=request.user, time__gte=now()).order_by("time")
    return render(request, "to-do-list/reminders.html", context)

    #return redirect("reminders")


# 4. Categorize Tasks
@login_required(login_url='/login/')
def categorize_tasks(request):
    if request.method == "POST":
        task_id = request.POST.get("task_id")
        category = request.POST.get("category")
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.category = category
        task.save()
        return redirect("categorize_tasks")
    tasks = Task.objects.filter(user=request.user)
    categorized_tasks = {}
    for task in tasks:
        if task.category not in categorized_tasks:
            categorized_tasks[task.category] = []
        categorized_tasks[task.category].append(task)
    return render(request, "to-do-list/categorize_tasks.html", {"categorized_tasks": categorized_tasks, 'tasks': tasks})


@login_required
def add_task(request):
    if request.method == "POST":
        task_name = request.POST.get("task_name")
        task_description = request.POST.get("task_description")

        #2-05-2025 updated
        recurrence = request.POST.get("recurrence")

        Task.objects.create(user=request.user, name=task_name, description=task_description, recurrence=recurrence)
        return redirect("manage_tasks")
    return render(request, "to-do-list/add_task.html")

@login_required(login_url='/login/')
def assign_category(request):
    if request.method == "POST":
        task_id = request.POST.get("task_id")
        category = request.POST.get("category")
        
        try:
            # Ensure the task belongs to the logged-in user
            task = Task.objects.get(id=task_id, user=request.user)
            task.category = category
            task.save()
            return redirect("assign_category")
        except ObjectDoesNotExist:
            # Handle the case where the task does not exist
            error_message = "The selected task does not exist or does not belong to you."
            tasks = Task.objects.filter(user=request.user)
            return render(request, "to-do-list/assign_category.html", {"tasks": tasks, "error_message": error_message})
    
    # GET request - Show tasks to assign categories
    tasks = Task.objects.filter(user=request.user)
    return render(request, "to-do-list/assign_category.html", {"tasks": tasks})

@login_required
def update_priority(request, task_id):
    try:
        # Check if the task exists and belongs to the logged-in user
        task = Task.objects.get(id=task_id, user=request.user)
    except Task.DoesNotExist:
        # Redirect or show an error if the task is not found
        return render(request, "error.html", {"message": "Task does not exist or does not belong to you."})

    if request.method == "POST":
        # Get the new priority from the form
        priority = request.POST.get("priority")
        task.priority = priority
        task.save()
        return redirect("set_priorities")  # Redirect to categorized tasks

    # Render the priority update page for GET requests
    return render(request, "update_priority.html", {"task": task})


import logging

logger = logging.getLogger(__name__)

@login_required
def add_reminder(request, task_id):
    task = Task.objects.get(id=task_id, user=request.user)
    if request.method == 'POST':
        reminder_date = request.POST['reminder_date']
        reminder_time = request.POST['reminder_time']
        task.reminder_date = reminder_date
        task.reminder_time = reminder_time
        task.save()
        
        reminder_datetime = datetime.combine(datetime.strptime(reminder_date, '%Y-%m-%d').date(), 
                                              datetime.strptime(reminder_time, '%H:%M').time())
        reminder_datetime = make_aware(reminder_datetime)

        # Log the reminder_datetime for debugging
        logger.info(f"Scheduling reminder email for task {task.id} at {reminder_datetime}")

        # Schedule the reminder email
        send_reminder_emails.apply_async(args=[task.id], eta=reminder_datetime)
        
        return redirect('reminders')

    return render(request, 'to-do-list/add_reminder.html', {'task':task})
