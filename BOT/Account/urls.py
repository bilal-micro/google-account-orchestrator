from django.urls import path
from .views import *
urlpatterns = [
    path('' , generteView.get),
    path('start' , generteView.post),
    path('test' , testColese),
]