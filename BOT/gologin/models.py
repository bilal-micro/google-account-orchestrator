from django.db import models

# Create your models here.

class goLogin(models.Model):
    token = models.TextField()
    