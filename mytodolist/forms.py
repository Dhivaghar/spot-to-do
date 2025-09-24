from django.forms import ModelForm
from .models import *

class Users_Form(ModelForm):
    class Meta:
        model = User
        fields = '__all__'