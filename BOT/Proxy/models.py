from django.db import models
from django.db.models import Manager 
from django.db.models import Q

# Create your models here.

class ProxyManager(Manager):
    def checkVerfied(self):
        list = super().get_queryset()
        return list.filter((Q(verfied = True) | Q(unique_ip=True)) & Q(used = False))

class Proxy(models.Model):
    IP = models.CharField(max_length = 100)
    Port = models.CharField(max_length = 100)
    userName = models.CharField(null = True , max_length = 100)
    paasword = models.CharField(null = True , max_length = 100)
    verfied = models.BooleanField(default = False)
    unique_ip = models.BooleanField(default = False)
    used = models.BooleanField(default = False)
    region = models.CharField(max_length = 100 , null = True)
    objects  = ProxyManager()

    def __str__(self) -> str:
        return self.IP