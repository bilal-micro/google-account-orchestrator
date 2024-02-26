from django.shortcuts import render
from django.http import HttpResponse
from Rate.models import Rate
from django.views.decorators.csrf import csrf_exempt
from .rate import RateCreator
# Create your views here.
import json
class RateView():
    def get(request):
        rates =  Rate.objects.all()
        context = {}
        context['rates'] = rates
        return render(request , "rating.html" , context=context)
    @csrf_exempt
    def post(request):
        print(request.body)
        data = json.loads(request.body)
        rate_link = data['rate_link']
        number_traffic = data['number_traffic'] 
        timer = data['timer']       
        rate = RateCreator(Rate.objects.filter(link = rate_link))
        rate.start_rate(rate_link , number_traffic , timer)
        return HttpResponse("Done")