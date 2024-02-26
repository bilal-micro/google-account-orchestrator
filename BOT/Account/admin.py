from django.contrib import admin
from .models import Account,Category
# Register your models here.

class AccountAdmin(admin.ModelAdmin):
    list_display = ['userName' , 'password' , 'email' , 'category']
    #fields = ['userName' , 'password' , 'email']

admin.site.register(Account , AccountAdmin)
admin.site.register(Category)