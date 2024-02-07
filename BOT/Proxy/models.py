from django.db import models
from django.db.models import Manager 
from django.db.models.query import QuerySet
# Create your models here.

class ProxyManager(Manager):
    def checkVerfied(self):
        list = super().get_queryset()
        return list.filter(verfied = True)

class Proxy(models.Model):
    IP = models.CharField(max_length = 100)
    Port = models.CharField(max_length = 100)
    userName = models.CharField(null = True , max_length = 100)
    paasword = models.CharField(null = True , max_length = 100)
    verfied = models.BooleanField(default = False)
    objects  = ProxyManager()

    def __str__(self) -> str:
        return self.IP