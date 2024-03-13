import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from Generator.Services.gologin_lib import GoLogin_OBJ
from Generator.Services.gologin_lib import getRandomPort
from gologin.models import goLogin as module
import random
import secrets
import string
import requests
from Generator.models import Account
from ..models import Content
from ..models import RateLog
from Proxy.models import Proxy
class RateCreator:

    def __init__(self , rate):
        self.token = module.objects.all()[0].token
        self.rate = rate
    def profile_create(self):
        proxy = False
        if(len(Proxy.objects.all()) > 0):
            proxy = True
            self.random_proxy = Proxy.objects.all()[random.randint(0 , len(Proxy.objects.all()))]
        gl = GoLogin_OBJ({
            "token": self.token,
            })
        profile_id = gl.create({
            "name": 'profile_mac',
            "os": 'mac',
            "navigator": {
                "language": 'en-US',
                "userAgent": 'random', 
                "resolution": 'random',
                "platform": 'mac',
            },
            'proxyEnabled': proxy, 
            'proxy': {
                'host': self.random_proxy.IP,
                'port': self.random_proxy.Port,
                'username': self.random_proxy.userName,
                'password': self.random_proxy.password,
            },
            "webRTC": {
                "mode": "alerted",
                "enabled": True,
            },
        })
        profile = gl.getProfile(profile_id)
        print('new profile name=', profile.get("id"))
        return profile.get("id")
    

    def start_rate(self , link , number_rates):
        id = []
        accounts = Account.objects.all()[0 : number_rates]
        rates = Content.objects.filter(category = self.rate.category)
        for i in range(number_rates):
            id_profile = self.profile_create()
            id.append(id_profile)
        for i in id:
            gl = GoLogin_OBJ({
                "token": self.token,
                "profile_id": f"{i}",
                })

            if platform == "linux" or platform == "linux2":
                chrome_driver_path = "./chromedriver"
            elif platform == "darwin":
                chrome_driver_path = "./mac/chromedriver"
            elif platform == "win32":
                chrome_driver_path = "chromedriver.exe"

            debugger_address = gl.start()
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            driver = webdriver.Chrome(executable_path=chrome_driver_path, options=chrome_options)
            for cookie in accounts[i].cookies:
                driver.add_cookie(cookie)
            driver.get(link)
            
            time.sleep(10)
            state = self.rate(driver , self.rate.number_stars , rates[random.randint(0 , len(rates))].content)
            if state == "Done":
                driver.close()
                time.sleep(3)
                gl.stop()
                
    def rate(self , driver , number_stars , content_rate):
        element = driver.find_element(By.CSS_SELECTOR, '[aria-label="كتابة مراجعة"]').click()
        time.sleep(.4 * random.randint(1 ,5))
        driver.find_element(By.CSS_SELECTOR , '[data-rating="{0}"]'.format(str(number_stars))).click()
        time.sleep(.4 * random.randint(1 ,5))
        element = driver.find_element(By.CSS_SELECTOR, '[aria-label="كتابة مراجعة"]')
        self.enter_data_in_field(element , content_rate)
        element = driver.find_element(By.CSS_SELECTOR, '[jsaction="click:cOuCgd; mousedown:UX7yZ; mouseup:lbsD7e; mouseenter:tfO1Yc; mouseleave:JywGue; touchstart:p6p2H; touchmove:FwuNnf; touchend:yfqBxc; touchcancel:JMtRjd; focus:AHmuwe; blur:O22p3e; contextmenu:mg9Pef;mlnRJb:fLiPzd"]').click()
        RateLog.objects.create(
            rate = self.rate,
            content = content_rate
        ).save()
        return "Done"

    def enter_data_in_field(self , element , data):
        for char in data :
            element.send_keys(char)
            time.sleep(.4 * random.randint(1 , 3))