from django.db import models

# Create your models here.

class GoLogin(models.Model):
    token = models.TextField()
    