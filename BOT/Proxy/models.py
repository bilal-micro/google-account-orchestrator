from django.db import models

# Create your models here.

class Proxy(models.Model):
    IP = models.CharField(max_length = 100)
    Port = models.CharField(max_length = 100)
    userName = models.CharField(null = True , max_length = 100)
    paasword = models.CharField(null = True , max_length = 100)