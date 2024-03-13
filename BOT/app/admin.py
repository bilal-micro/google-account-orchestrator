from django.contrib import admin
from Generator.models import *
from gologin.models import *
from Proxy.models import *
from Rate.models import *
from sms_activate.models import *
from VPN.models import *
# Register your models here.



admin.site.register(Account)
admin.site.register(GoLogin)
admin.site.register(Proxy)
admin.site.register(Rate)
admin.site.register(RateLog)
admin.site.register(Content)
admin.site.register(Category)
admin.site.register(Number)
admin.site.register(VPN)
