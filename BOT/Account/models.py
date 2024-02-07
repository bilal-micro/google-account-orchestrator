from django.db import models
from Proxy.models import Proxy
# Create your models here.

class Account(models.Model):
    userName = models.CharField(max_length = 100)
    password = models.CharField(max_length = 100)
    email = models.CharField(max_length = 100)
    proxy = models.ForeignKey(Proxy , on_delete = models.CASCADE , null = True) 
    cookies = models.TextField()
    useragent = models.TextField()
    verfied = models.BooleanField(default = False)