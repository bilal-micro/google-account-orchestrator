import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from gologin.Services.gologin_lib import GoLogin_OBJ
from gologin.Services.gologin_lib import getRandomPort
from gologin.models import goLogin as module
from pyautogui import click, hotkey, press, size, typewrite

import random
import secrets
import string
import pathlib
from Generator.models import Account
from ..models import RateLog
from Proxy.models import Proxy

WIDTH, HEIGHT = size()


class RateCreator:

    def __init__(self):
        self.token = module.objects.all()[0].token

    def profile_create(self , account):
        proxy = False
        self.random_proxy = account.proxy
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
    

    def start_rate(self , link , number_rates , number_stars , contentRates , delay_value):
        id = []
        accounts = Account.objects.all()[0 : number_rates]
        rates = contentRates
        for i in range(number_rates):
            gl = GoLogin_OBJ({
                "token": self.token,
                "profile_id": f"{self.profile_create(accounts[i])}",
                })

            debugger_address = gl.start()
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            chrome_user_data_directory = f"{pathlib.Path().resolve()}\\Generator\\Data\\accounts_data\\{accounts[i].use_data}"

            chrome_options.add_argument("--user-data-dir=" + chrome_user_data_directory)

            driver = webdriver.Chrome(executable_path="chromedriver.exe", options=chrome_options)
            time.sleep(4)

            driver.get(link)
            
            time.sleep(10)
            state = self.rate(driver , number_stars , rates[random.randint(0 , len(rates))] , accounts[i] , number_rates , i)
            if state == "Done":
                driver.close()
                time.sleep(3)
                gl.stop()
            time.sleep(delay_value)
    def rate(self , driver , number_stars , content_rate , account , number_all_rates , number_rate_id):
        time.sleep(3)
        element = driver.find_element(By.CSS_SELECTOR, '[aria-label="كتابة مراجعة"]').click()
        time.sleep(.4 * random.randint(1 ,5))
        
        click(WIDTH / 2, HEIGHT / 2)                            
        element = driver.find_element(By.CSS_SELECTOR , '.RAKQ3e.robzGe')
        element.find_element(By.CSS_SELECTOR , '[data-rating="{0}"]'.format(str(number_stars))).click()
        time.sleep(.4 * random.randint(1 ,5))
        element = driver.find_element(By.CSS_SELECTOR, '[aria-label="كتابة مراجعة"]')
        self.enter_data_in_field(element , content_rate)
        element = driver.find_element(By.CSS_SELECTOR, '[jsaction="click:cOuCgd; mousedown:UX7yZ; mouseup:lbsD7e; mouseenter:tfO1Yc; mouseleave:JywGue; touchstart:p6p2H; touchmove:FwuNnf; touchend:yfqBxc; touchcancel:JMtRjd; focus:AHmuwe; blur:O22p3e; contextmenu:mg9Pef;mlnRJb:fLiPzd"]').click()
        RateLog.objects.create(
            link = driver.current_url,
            Number_traffic_all = number_all_rates,
            number_stars = number_stars,
            account = account , 
            content = content_rate,
            Number_traffic_sent = number_rate_id,
        ).save()
        return "Done"

    def enter_data_in_field(self , element , data):
        for char in data :
            element.send_keys(char)
            time.sleep(.4 * random.randint(1 , 3))