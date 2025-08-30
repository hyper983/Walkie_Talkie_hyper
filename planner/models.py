from django.contrib.auth.models import AbstractUser
from django.db import models

class Subscription(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    features = models.TextField()

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True, blank=True)

class LearningPlan(models.Model):
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE, related_name='learning_plans')
    title = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class LearningResource(models.Model):
    plan = models.ForeignKey(LearningPlan, on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=200)
    url = models.URLField()
    resource_type = models.CharField(max_length=50) # e.g., 'video', 'article', 'documentation'

    def __str__(self):
        return self.title

class Exercise(models.Model):
    plan = models.ForeignKey(LearningPlan, on_delete=models.CASCADE, related_name='exercises')
    question = models.TextField()
    answer = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.question[:50]
