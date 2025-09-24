from django.contrib import admin
from .models import *
from django.contrib.auth.admin import UserAdmin

# Register your models here.
# admin.site.register(Users)

# class CustomUserAdmin(UserAdmin):
#     # Define the layout of fields on the change (edit) page
#     fieldsets = UserAdmin.fieldsets + (
#         (None, {'fields': ('phone',)}),
#     )
#     # Define the layout of fields on the add (create) page
#     add_fieldsets = UserAdmin.add_fieldsets + (
#         (None, {'fields': ('phone',)}),
#     )

# admin.site.register(CustomUser, CustomUserAdmin)
# admin.site.register(Task)
# admin.site.register(Reminder)