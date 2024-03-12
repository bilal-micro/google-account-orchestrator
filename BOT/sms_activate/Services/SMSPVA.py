import requests
from sms_activate.models import Number

class SMS():
    token_sms = ""
    allowed_number = 0
    def __init__(self , token , number_quant):
        self.token_sms = token
        self.allowed_number = number_quant

    def get_number(self , proxy_used):
        data = ""
        while True:
            if self.allowed_number == 0:
                print("started")
                # if self.proxy_require:
                #     proxy_used.verfied = False
                #     proxy_used.save()
                # else:
                return "SWAPPED"
            url = f"https://sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=getNumber&service=go&country=22&maxPrice=10&verification=false"
            response  = requests.get(url)
            print(response.content.decode())
            data = str(response.content.decode()).split(':')

            Number.objects.create(
                phoneNumber = data[1],
                access_id = data[2],
                country = 'India',
            ).save()
            if "NO_NUMBERS" not in response.content.decode():
                self.allowed_number-=self.allowed_number
                break
            break
        return f"{data[1]}:{data[2]}"
    
    def cancelActivation(self , phone , access_id):
        url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=8&id={access_id}&forward=$forward"
        response = requests.get(url)
        return response.content.decode()

    def getOTP(self , phone , access_id):
        otp = ""
        while True:
            url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=getStatus&id={access_id}"
            response = requests.get(url)
            print(response.content)
            if "STATUS_OK" in response.content.decode():
                otp = response.content.decode().split(':')[1]
                break
        return otp

    def doneActivate(self , phone , access_id):
        url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=6&id={access_id}&forward=$forward"
        response = requests.get(url)
        return response.content.decode()