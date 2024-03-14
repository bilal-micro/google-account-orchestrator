from django.contrib import admin
from Generator.models import *
from gologin.models import *
from Proxy.models import *
from Rate.models import *
from sms_activate.models import *
from VPN.models import *
# Register your models here.

class AccountAdmin(admin.ModelAdmin):
    list_display = [ 'userName' ,'password' , 'email','proxy' ,'cookies' ,'useragent' ,'verfied',]

class ProxyAdmin(admin.ModelAdmin):
    list_display = [
            'IP' ,
            'Port' ,
            'userName',
            'paasword' ,
            'verfied',
            'unique_ip' ,
            'used',
            'region' 
    ]

class RateAdmin(admin.ModelAdmin):
    list_display = [
            'Link',
            'Number_traffic',
            'number_stars',
            'category'
    ]

class RateLogAdmin(admin.ModelAdmin):
    list_display = [
        'rate' ,
        'content' 
    ]

class ContentAdmin(admin.ModelAdmin):
    list_display = [
            'content',
            'category' 
    ]

class NumberAdmin(admin.ModelAdmin):
    list_display = [
        'phoneNumber',
        'country',
        'access_id' 
    ]

class VPNAdmin(admin.ModelAdmin):
    list_display = [
        'vpn_name',
        'connect_btn' ,
        'disconnect_btn' ,
        'id_window' 
    ]


admin.site.register(Account , AccountAdmin)
admin.site.register(goLogin)
admin.site.register(Proxy , ProxyAdmin)
admin.site.register(Rate , RateAdmin)
admin.site.register(RateLog , RateLogAdmin)
admin.site.register(Content)
admin.site.register(Category)
admin.site.register(Number , NumberAdmin)
admin.site.register(VPN , VPNAdmin)

