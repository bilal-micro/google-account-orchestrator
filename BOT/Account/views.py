from django.shortcuts import render
from django.http import HttpResponse
from Account.Services.generator import generator
from django.views.decorators.csrf import csrf_exempt
import json
from django.db.models.functions import Cast, Coalesce
from Proxy.models import Proxy as proxies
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
        use_proxy = data['use_proxy']      
        use_vpn = data['use_vpn']
        generate = generator(int(number_allowed) , use_proxy , use_vpn)
        generate.generate(int(account_number))
        generate.clear_unverfied_accounts()
        return HttpResponse("Done")


def testColese(request):
    list = proxies.objects.all()
    if proxies.objects.checkVerfied() in list:
        print("hmm")
    print(proxies.objects.checkVerfied())
    return HttpResponse(proxies.objects.checkVerfied())