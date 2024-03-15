from django.db import models
from Generator.models import Account
# Create your models here.


class RateLog(models.Model):
    Link = models.URLField()
    Number_traffic_all = models.IntegerField()
    Number_traffic_sent = models.IntegerField(default = 0)
    number_stars = models.IntegerField(default = 4)
    account = models.ForeignKey(Account , on_delete = models.CASCADE)
    content = models.TextField()

    time = models.TimeField(auto_now_add = True)
