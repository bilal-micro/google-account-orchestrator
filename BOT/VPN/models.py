from django.db import models

# Create your models here.

class VPN(models.Model):
    vpn_name = models.CharField(max_length=100)
    connect_btn = models.ImageField(null=True)
    disconnect_btn = models.ImageField(null=True)
    id_window = models.IntegerField(default = 0)