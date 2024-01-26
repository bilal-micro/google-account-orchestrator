from django.db import models

# Create your models here.

class Number(models.Model):
    phoneNumber = models.CharField(max_length = 100)
    country = models.CharField(max_length = 100)
    access_id = models.CharField(max_length = 100)