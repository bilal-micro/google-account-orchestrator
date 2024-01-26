from django.urls import path
from .views import *
urlpatterns = [
    path("" , RateView.get),
    path("start" , RateView.post)
]