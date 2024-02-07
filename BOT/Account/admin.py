from django.contrib import admin
from .models import Account
# Register your models here.

class AccountAdmin(admin.ModelAdmin):
    list_display = ['userName' , 'password' , 'email']
    #fields = ['userName' , 'password' , 'email']

admin.site.register(Account , AccountAdmin)