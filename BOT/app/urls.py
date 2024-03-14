from django.urls import path
from .views import *

app_name = 'app'

urlpatterns = [
    path('generate' , generteView.get , name="generateGet"),
    path('generate_start' , generteView.post , name="generatePost"),
    path('rate' , RateView.get , name='rateGet'),
    path('rate_start' , RateView.post , name='ratePost'),
    path("proxy" , uploadProxy , name="uploadProxy")

]