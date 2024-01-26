from django.contrib import admin
from .models import Proxy
# Register your models here.

class ProxyAdmin(admin.ModelAdmin):
    list_display = ['IP' , 'Port']

admin.site.register(Proxy , ProxyAdmin)