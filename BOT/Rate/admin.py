from django.contrib import admin
from .models import Rate,RateLog,Category , Content
# Register your models here.

class RateAdmin(admin.ModelAdmin):
    list_display = ['Link' , 'Number_traffic' , 'number_stars' , 'category']
class RateLogAdmin(admin.ModelAdmin):
    list_display = ['rate' , 'content']

admin.site.register(Rate , RateAdmin)
admin.site.register(RateLog , RateLogAdmin)
admin.site.register(Category)
admin.site.register(Content)