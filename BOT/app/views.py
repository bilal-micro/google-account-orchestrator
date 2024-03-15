from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json
from Proxy.models import Proxy as proxies
from Rate.Services.rate import RateCreator
from Proxy.models import Proxy
from Generator.Services.generator import generator
# Create your views here.

class generteView():
    def get(request):
        return render(request , "generating.html")
    @csrf_exempt
    def post(request):
        data = json.loads(request.body)
        number_allowed = data['number_allowed']
        account_number = data['account_number']  
        use_proxy = data['use_proxy']      
        use_vpn = data['use_vpn']
        ratio = int(data['ratio'])
        min_day = 24 * 60
        delay_value = min_day / ratio

        generate = generator(int(number_allowed) , use_proxy , use_vpn , delay_value)
        generate.generate(int(account_number))
        generate.clear_unverfied_accounts()
        return HttpResponse("Done")
    
class RateView():
    def get(request):
        context = {}
        return render(request , "rating.html" , context=context)
    @csrf_exempt
    def post(request):
        data = request.POST
        rate_link = data['link']
        number_traffic = data['number_traffic'] 
        timer = data['timer']
        stars = data['stars']
        ratio = data['time'] 
        min_day = 24 * 60
        delay_value = min_day / ratio
        content = request.FILES['file'].read()
        contents = str(content.decode()).split('\r\n')
        
        print(request.FILES)
        print(request.POST)
        rate = RateCreator()
        rate.start_rate(link=rate_link , number_rates=number_traffic , number_stars=stars, contentRates=contents , delay_value = delay_value)
        return HttpResponse(200)

@csrf_exempt
def uploadProxy(request):
    if request.method == 'POST':
        proxies = request.FILES['file'].read()
        print(proxies)
        proxies_lines = str(proxies.decode()).split('\r\n')
        for proxy in proxies_lines:
            proxy_details = proxy.split(':')
            ip = proxy_details[0]
            port = proxy_details[1]
            user = proxy_details[2]
            passw = proxy_details[3]
            Proxy.objects.create(IP = ip , Port = port , userName = user , paasword = passw , unique_ip = True , region = "random" ).save()
        return HttpResponse(200)
    elif request.method == 'GET':
        return render(request , "add_proxy.html" )
