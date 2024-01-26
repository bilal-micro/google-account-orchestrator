from django.shortcuts import render
from django.http import HttpResponse
from .generator import generator
from django.views.decorators.csrf import csrf_exempt
import json
# Create your views here.

class generteView():
    def get(request):
        return render(request , "generating.html")
    @csrf_exempt
    def post(request):
        print(request.body)
        data = json.loads(request.body)
        number_allowed = data['number_allowed']
        account_number = data['account_number']        
        generate = generator(int(number_allowed))
        generate.generate(int(account_number))
        return HttpResponse("Done")

