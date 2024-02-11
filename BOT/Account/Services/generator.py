import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from .gologin_lib import GoLogin_OBJ
from .gologin_lib import getRandomPort
from gologin.models import GoLogin
import random
import secrets
import string
import requests
from Account.models import Account
from sms_activate.models import Number
from Proxy.models import Proxy as proxies
from selenium.webdriver.chrome.service import Service
import undetected_chromedriver as uc
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException , ElementNotInteractableException
import pyautogui
from django.db.models.functions import  Coalesce
from .VPNSwapper import Swapper

class generator:
    token_sms = "***REMOVED***"
    allowed_number = 0
    random_proxy = None
    useragent_used = []
    swapp = Swapper()
    def __init__(self , allowed_number , proxy_require):
        self.token = GoLogin.objects.all()[0].token

        self.allowed_number = allowed_number
        self.proxy_require = proxy_require

    def get_randrom_unique_useragent(self):
        file = open("./Account/Data/useragent.txt")
        data = file.readlines()
        useragent = data[random.randint(0 , len(data) - 1)]
        while useragent in self.useragent_used:
            useragent = data[random.randint(0 , len(data) - 1)]
        return useragent

    def get_random_name(self):
        name = open("./Account/Data/names.txt" , 'r')
        data = name.readlines()
        fname = data[random.randint(0 , 999)]
        return fname
    
    def get_random_email(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(10))
        return random_string

    def get_random_pass(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(20))
        return random_string

    def generate(self , number_accounts):
        profiles_id = []
        proxy_used = []
        if not self.proxy_require:
            # swap_State = self.swapp.VPN(0)
            swap_State = "SWAPPED"
            print(swap_State)
            while swap_State != "SWAPPED":
                pass
        for id in range(number_accounts): 
            random_proxy = None
            chrome_options = webdriver.ChromeOptions()
            if self.proxy_require:
                while proxies.objects.count() <= len(proxy_used):
                    pass
                if(len(proxies.objects.all()) > 0):
                    random_proxy = None
                    if len(proxies.objects.checkVerfied()) > 1:
                        random_proxy = proxies.objects.checkVerfied()[random.randint(0 , len(proxies.objects.checkVerfied()) - 1)]
                    elif len(proxies.objects.checkVerfied()) == 1:
                        print("1 VERFY")
                        random_proxy = proxies.objects.checkVerfied()[0]

                    if (random_proxy in proxy_used) or random_proxy is None:
                        temp_proxies = proxies.objects.all()
                        print(proxy_used)
                        if len(proxy_used) > 0 and proxy_used[0] is not None:
                            for item in proxy_used:
                                temp_proxies = temp_proxies.exclude(IP = item.IP)
                        if len(temp_proxies) > 0:
                            random_proxy = temp_proxies[random.randint(0 , len(temp_proxies) - 1)]

                print(self.random_proxy)
                proxy_used.append(random_proxy)
                proxy = f"{random_proxy.IP}:{random_proxy.Port}"
                chrome_options.add_argument(f'--proxy-server={proxy}')
            self.random_proxy = random_proxy
            profiles_id.append(self.profile_create())

            gl = GoLogin_OBJ({
                "token": self.token,
                "profile_id": profiles_id[id]
                })
            debugger_address = gl.start()
            chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            useragent = self.get_randrom_unique_useragent()
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument(f"user-agent={useragent}")

            driver = webdriver.Chrome(options=chrome_options)
            driver.get("https://accounts.google.com/signup")
            print("GETTED")
            time.sleep(2)
            # if self.proxy_require:
            #     pyautogui.typewrite(random_proxy.userName)
            #     pyautogui.press('tab')
            #     pyautogui.typewrite(random_proxy.paasword)
            #     pyautogui.press('enter')            
            time.sleep(5)
            state = self.enter_data(driver , random_proxy , useragent)
            if state == "Done":
                driver.close()
                proxy_used.remove(random_proxy)
                time.sleep(3) 
                #gl.stop()
            elif state == "SWAPPED":
                driver.close()
                # if not self.proxy_require:
                    # value = self.swapp.VPN(0)
                # proxy_used.remove(self.random_proxy)
                continue
            elif state == "Error":
                driver.close()
                continue
            else:
                while driver:
                    pass
            self.swapp.VPN(0)

    def enter_data(self , driver , proxy_used , user_agent):
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        genders = ["Female" , 'Male']
        fname = self.get_random_name()
        element = driver.find_element(By.ID , 'firstName')
        self.enter_data_in_field(element , fname)
        element = driver.find_element(By.ID , 'lastName')
        self.enter_data_in_field(element , self.get_random_name())
        time.sleep(2)
        
        # driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div/div/div/button').click()
        time.sleep(4)
        print("month")
        element = driver.find_element(By.ID , 'month')
        Select(element).select_by_visible_text(months[random.randint(0 , 11)])
        time.sleep(.4 * random.randint(1 , 3))
        print("day")
        element = driver.find_element(By.ID , 'day').send_keys(random.randint(1 , 25)) 
        time.sleep(.4 * random.randint(1 , 3))
        element = driver.find_element(By.ID , 'year').send_keys(random.randint(2004 , 2008))
        time.sleep(.4 * random.randint(1 , 3))
        element = driver.find_element(By.ID , 'gender')
        Select(element).select_by_visible_text(genders[random.randint(0 , 1)])
        time.sleep(.4 * random.randint(1 , 3))
        element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div/div/div/button').click()
        time.sleep(6)
        #email select section
        email = self.get_random_email()
        passw = self.get_random_pass()

        acc = Account.objects.create(
            userName = fname,
            password = passw,
            email = f"{fname}{email}@gmail.com",
            cookies = driver.get_cookies(),
            proxy = proxy_used,
            useragent = user_agent,
        )
        acc.save()
        try:
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        except NoSuchElementException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        except ElementNotInteractableException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     

        time.sleep(6)
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[0]
        self.enter_data_in_field(element , passw)            
        
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[1]
        self.enter_data_in_field(element , passw)    
        element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        time.sleep(8)
        #PhoneNumber section
        try:
            while True:
                element = driver.find_element(By.ID , 'phoneNumberId')
                # if self.allowed_number == 0:
                #     return "OUT OF Number"
                number = self.get_number(proxy_used)
                if "SWAPPED" in number :
                    return "SWAPPED"
                else:
                    number = number.split(':')
                self.enter_data_in_field(element , f"+{number[1]}")    
                element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
                try:
                    driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/div/div[2]/div[2]/div/text()')
                    time.sleep( 2 * 61)
                    self.cancelActivation(number[1] , number[0])
                except:
                    break   
            otp = ""
            while True:
                time.sleep( 2 * 61)
                print("timer done")
                otp = self.getOTP(number[1] , number[0])
                print(otp)
                if otp != "ACCESS_READY":
                    self.doneActivate(number[1] , number[0])
                    break
                back_btn = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[2]/div/div/button').click()
                while True:
                    self.cancelActivation(number[1] , number[0])
                    element = driver.find_element(By.ID , 'phoneNumberId')
                    number = self.get_number(proxy_used).split(':')
                    self.enter_data_in_field(element , f"+{number[1]}")    
                    element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
                    try:
                        driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/div/div[2]/div[2]/div/text()')
                        time.sleep( 2 * 61)
                        self.cancelActivation(number[1] , number[0])
                    except:
                        break   
            if self.proxy_require:
                proxy_used.verfied = True
                proxy_used.save()
            code = driver.find_element(By.ID , 'code').send_keys(otp)
            time.sleep(.4 * random.randint(1 , 4))
            driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[1]/div/div/button').click()
        except Exception as ex:
            return "Error"
        #Accept Terms
        acc.cookies = driver.get_cookies()
        acc.save()
        time.sleep(5)
        try:
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[1]/div/h1/span')
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div[2]/div/div/button').click()     
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div[1]/div/div/button').click()     
        except NoSuchElementException:
            return "Not Done"
        acc.verfied = True
        acc.save()
        return "Done"

    def enter_data_in_field(self , element , data):
        for char in data :
            element.send_keys(char)
            time.sleep(.4 * random.randint(1 , 3))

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



    def profile_create(self):
        print(self.token)
        gl = GoLogin_OBJ({
            "token": self.token,
            })
        profile_id = gl.create({
            "name": 'profile_mac',
            "browserType": "chrome",
            "orbita_version" : "114",
            "os": 'win',
            "navigator": {
                "language": 'en-US',
                "userAgent": 'random', # Your userAgent (if you don't want to change, leave it at 'random')
                "resolution": 'random', # Your resolution (if you want a random resolution - set it to 'random')
                "platform": 'win64',
            },
            "timezone": {
                "enabled": True,
                "fillBasedOnIp": True,
                "timezone": "string"
            },
            'proxyEnabled': True, 
            'proxy': {
                'mode': 'socks5',
                'host': f'{self.random_proxy.IP}',
                'port': f'{self.random_proxy.Port}',
                'username': f'{self.random_proxy.userName}',
                'password': f'{self.random_proxy.paasword}',
            },
            "audioContext": {
                "mode": "off"
            },
            "canvas": {
                "mode": "off"
            },
            "fonts": {
                "families": [
                    "string"
                ],
                "enableMasking": True,
                "enableDomRect": True
            },
            "mediaDevices": {
                "videoInputs": 0,
                "audioInputs": 0,
                "audioOutputs": 0,
                "enableMasking": False
            },
            "webRTC": {
                "mode": "alerted",
                "enabled": True,
                "customize": True,
                "localIpMasking": False,
                "fillBasedOnIp": True,
                "publicIp": "string",
                "localIps": [
                    "string"
                ]
            },
            "webGL": {
                "mode": "noise"
            },
            "clientRects": {
                "mode": "noise"
            },
            "webGLMetadata": {
                "mode": "mask",
                "vendor": "string",
                "renderer": "string"
            },
            "webglParams": [],
            "googleClientId": "string",
            "chromeExtensions": [],
            "folders": [],
        })
        print(profile_id)
        profile = gl.getProfile(profile_id)
        print('new profile name=', profile.get("id"))
        return profile.get("id")