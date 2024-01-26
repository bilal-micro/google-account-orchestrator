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
from .models import Account
from sms_activate.models import Number
from Proxy.models import Proxy as proxies
from selenium.webdriver.chrome.service import Service
import undetected_chromedriver as uc
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException , ElementNotInteractableException
import pyautogui

class generator:
    token_sms = "***REMOVED***"
    allowed_number = 0
    random_proxy = None
    def __init__(self , allowed_number):
        self.token = GoLogin.objects.all()[0].token
        self.allowed_number = allowed_number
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

    def get_random_name(self):
        name = open("./Account/names.txt" , 'r')
        data = name.readlines()
        fname = data[random.randint(0 , 999)]
        return fname
    
    def get_random_email(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(5))
        return random_string

    def get_random_pass(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(12))
        return random_string

    def generate(self , number_accounts):
        profiles_id = []
        # for i in range(number_accounts):
            # profiles_id.append(self.profile_create())

        for id in range(number_accounts): 
            gl = GoLogin_OBJ({
                "token": self.token,
                "profile_id": f"{id}",
                })
            print(f"STARTED {id}")
            chrome_driver_path = "./chromedriver.exe"
            service = Service(executable_path=chrome_driver_path)
            # debugger_address = gl.start(
            chrome_options = uc.ChromeOptions()
            proxy = False
            if(len(proxies.objects.all()) > 0):
                proxy = True
                self.random_proxy = proxies.objects.all()[random.randint(0 , len(proxies.objects.all()) - 1)]

            # Set up credentials for the proxy (if needed)

            # chrome_options.add_argument(f'--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/105.0.5195.52 Safari/537.36')
            # chrome_options.binary_location = "./chromedriver.exe"
            proxy = f"{self.random_proxy.IP}:{self.random_proxy.Port}"
            chrome_options.add_argument(f'--proxy-server={proxy}')
            chrome_options.add_argument('--no-sandbox')
            # chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            driver = uc.Chrome(options=chrome_options, version_main=120)
            driver.get("https://accounts.google.com/signup")

            print("GETTED")
            time.sleep(2)
            pyautogui.typewrite(self.random_proxy.userName)
            pyautogui.press('tab')
            pyautogui.typewrite(self.random_proxy.paasword)
            pyautogui.press('enter')            
            time.sleep(5)
            state = self.enter_data(driver)
            if state == "Done":
                driver.close()
                time.sleep(3)
                gl.stop()

    def enter_data(self , driver):
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        genders = ["Female" , 'Male']
        fname = self.get_random_name()
        element = driver.find_element(By.ID , 'firstName')
        self.enter_data_in_field(element , fname)
        element = driver.find_element(By.ID , 'lastName')
        self.enter_data_in_field(element , self.get_random_name())
        time.sleep(1)
        # driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div/div/div/button').click()
        time.sleep(1)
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
        time.sleep(5)
        #email select section
        email = self.get_random_email()
        try:
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[1]/div/div/button').click()     
        except NoSuchElementException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[1]/div/div/button').click()     
        except ElementNotInteractableException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{fname}{email}")
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[1]/div/div/button').click()     

        time.sleep(2)
        passw = self.get_random_pass()
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[0]
        self.enter_data_in_field(element , passw)            
        
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[1]
        self.enter_data_in_field(element , passw)    
        element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
        time.sleep(5)
        #PhoneNumber section
        try:
            while True:
                element = driver.find_element(By.ID , 'phoneNumberId')
                if self.allowed_number == 0:
                    return "OUT OF Number"
                number = self.get_number().split(':')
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
                otp = self.getOTP(number[1] , number[0])
                if otp != "ACCESS_READY":
                    self.doneActivate(number[1] , number[0])
                    break
                back_btn = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[2]/div/div/button').click()
                while True:
                    self.cancelActivation(number[1] , number[0])
                    element = driver.find_element(By.ID , 'phoneNumberId')
                    number = self.get_number().split(':')
                    self.enter_data_in_field(element , f"+{number[1]}")    
                    element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
                    try:
                        driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/div/div[2]/div[2]/div/text()')
                        time.sleep( 2 * 61)
                        self.cancelActivation(number[1] , number[0])
                    except:
                        break   

            code = driver.find_element(By.ID , 'code').send_keys(otp)
            time.sleep(.4 * random.randint(1 , 4))
            driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[1]/div/div/button').click()

        except NoSuchElementException:
            pass
        #Accept Terms
        try:
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[1]/div/h1/span')
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div[2]/div/div/button').click()     
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div[1]/div/div/button').click()     
        except NoSuchElementException:
            return "Not Done"

        Account.objects.create(
            userName = fname,
            password = passw,
            email = f"{fname}{email}",
            cookies = driver.get_cookies(),
            proxy = self.random_proxy,
        ).save()

        return "Done"

    def enter_data_in_field(self , element , data):
        for char in data :
            element.send_keys(char)
            time.sleep(.4 * random.randint(1 , 3))


    def get_number(self):
        data = ""
        while True:
            if self.allowed_number == 0:
                break
            url = f"https://sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=getNumber&service=go&country=22&maxPrice=10&verification=false"
            response  = requests.get(url)
            print(response.content.decode())
            data = str(response.content.decode()).split(':')
            if "NO_NUMBERS" not in response.content.decode():
                break
            Number.objects.create(
                phoneNumber = data[1],
                access_id = data[2],
                country = 'India',
            ).save()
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
            if "STATUS_OK" in response.content.decode():
                otp = response.content.decode().split(':')[1]
                break
        return otp

    def doneActivate(self , phone , access_id):
        url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={self.token_sms}&action=setStatus&status=6&id={access_id}&forward=$forward"
        response = requests.get(url)
        return response.content.decode()
