import requests
from sms_activate.models import Number
import random
import time
class SMS():
    token_sms = ""
    countries= [
        {'region' : 'Russia' , 'code' : 0},
        {'region' : 'Chilie' , 'code' : 151},
        {'region' : 'Philipenes' , 'code' : 4},
        {'region' : 'Indonisia' , 'code' : 6},
        {'region' : 'England' , 'code' : 16},
        {'region' : 'Thailand' , 'code' : 52},
        {'region' : 'India' , 'code' : 22},
        {'region' : 'Malysia' , 'code' : 7},
    ]
    allowed_number = 0
    access_ids = []
    def __init__(self , token , number_quant):
        self.token_sms = token
        self.allowed_number = number_quant

    def get_number(self , proxy_used):
        data = ""
        while True:
            if self.allowed_number == 0:
                return "OUT OF NUMBER"
            country = self.countries[random.randint(0 , len(self.countries) - 1)]
            url = f"https://sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=getNumber&service=go&country={country['code']}&verification=false"
            response  = requests.get(url)
            print(response.content.decode())
            if "NO_BALANCE" in response.content.decode():
                return "NO FUNDS" 
            data = str(response.content.decode()).split(':')
            self.access_ids.append(data[2])
            Number.objects.create(
                phoneNumber = data[1],
                access_id = data[2],
                country = country['region'],
            ).save()

            break
        return f"{data[1]}:{data[2]}"
    
    def cancelActivation(self , phone , access_id):
        url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=8&id={access_id}&forward=$forward"
        response = requests.get(url)
        return response.content.decode()

    def cancelAll(self):
        counter = 0
        while len(self.access_ids) > counter:
            url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=8&id={self.access_ids[counter]}&forward=$forward"
            response = requests.get(url)
            if "EARLY_CANCEL_DENIED" in response.content.decode():
                time.sleep(125)
            elif "ACCESS_CANCEL" in response.content.decode():
                counter += 1

    def getOTP(self , phone , access_id):
        otp = "WAIT"
        while True:
            url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=getStatus&id={access_id}"
            response = requests.get(url)
            print(response.content)
            if "STATUS_OK" in response.content.decode():
                otp = response.content.decode().split(':')[1]
                self.allowed_number-=self.allowed_number
                break
        return otp

    def doneActivate(self , phone , access_id):
        url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=6&id={access_id}&forward=$forward"
        response = requests.get(url)
        return response.content.decode()