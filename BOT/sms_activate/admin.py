from django.contrib import admin
from .models import Number

# Register your models here.

class NumberAdmin(admin.ModelAdmin):
    list_display = ['phoneNumber' , 'country' , 'access_id']


admin.site.register(Number , NumberAdmin)