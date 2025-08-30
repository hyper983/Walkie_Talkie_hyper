from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email')

class LearningPlanForm(forms.Form):
    goal = forms.CharField(widget=forms.Textarea, label="What do you want to learn?")
    duration_weeks = forms.IntegerField(label="How many weeks do you want to study for?")
    hours_per_week = forms.IntegerField(label="How many hours per week can you commit?")
