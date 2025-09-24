from django.urls import path
from .views import *

urlpatterns = [
    # path('users/add/', UsersAdd),
    # path('users/', UsersList),
    # path('users/delete/<int:id>', DeleteUssers, name = 'user_delete'),
    # path('users/update/<int:id>', UpdateUser, name = 'user_update'),
    path('', MainPage, name = 'main_page'),
    path('login/', LoginPage, name = 'login_page'),
    path('logout/', LogoutUser, name = 'logout'),
    path('signup/', SignUpPage, name = 'signup_page'),
    #new
    path("manage_tasks/", manage_tasks, name="manage_tasks"),
    path("edit_task/<int:task_id>/", edit_task, name="edit_task"),
    path("delete_task/<int:task_id>/", delete_task, name="delete_task"),

    # 2. Set Priorities
    path("set_priorities/", set_priorities, name="set_priorities"),

    # 3. Reminders
    path("reminders/", reminders, name="reminders"),

    # 4. Categorize Tasks
    path("categorize_tasks/", categorize_tasks, name="categorize_tasks"),
    path("add_task/", add_task, name="add_task"),
    path("assign_category/", assign_category, name="assign_category"),
    path("update_priority/<int:task_id>/", update_priority, name="update_priority"),
    path("add_reminder/<int:task_id>/", add_reminder, name="add_reminder"),

]