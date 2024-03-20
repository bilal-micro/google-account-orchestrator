import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from gologin.Services.gologin_lib import GoLogin_OBJ
from gologin.Services.gologin_lib import getRandomPort
from gologin.models import goLogin as module
from pyautogui import click, hotkey, press, size, typewrite
import undetected_chromedriver as uc
from selenium.webdriver.support.ui import WebDriverWait
import pyautogui
import random
from selenium.webdriver.support import expected_conditions as EC
import secrets
import string
import pathlib
from Generator.models import Account
from ..models import RateLog
from Proxy.models import Proxy

WIDTH, HEIGHT = size()


class RateCreator:
    WIDTH, HEIGHT = pyautogui.size()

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
        accounts = Account.objects.all().filter(verfied = True)[0 : number_rates]
        rates = contentRates
        for i in range(number_rates):
            # gl = GoLogin_OBJ({
            #     "token": self.token,
            #     "profile_id": f"{self.profile_create(accounts[i])}",
            #     })
            random_proxy = accounts[i].proxy
            print(random_proxy.userName)
            # debugger_address = gl.start()
            chrome_options = Options()
            # chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            chrome_user_data_directory = f"{pathlib.Path().resolve()}\\Generator\\Data\\accounts_data\\{accounts[i].use_data}"

            chrome_options.add_argument("--user-data-dir=" + chrome_user_data_directory)
            pyautogui.click(self.WIDTH / 2, self.HEIGHT / 2)
            chrome_options.add_argument("--user-data-dir=" + chrome_user_data_directory)
            chrome_options.add_argument("--window-size=1024,800")
            # print(f'--proxy-server=socks5://{self.random_proxy.IP}:{self.random_proxy.Port}')
            chrome_options.add_argument(f'--proxy-server=http://{random_proxy.IP}:{random_proxy.Port}')
            chrome_options.add_argument('--no-sandbox')
            driver = uc.Chrome(driver_executable_path=f"{pathlib.Path().resolve()}\\chromedriver1.exe",options=chrome_options, version_main = 122)
            pyautogui.sleep(5)
            driver.get("https://www.google.com")
            pyautogui.sleep(2)
            pyautogui.typewrite(accounts[i].proxy.userName , interval=1)
            pyautogui.sleep(4)
            pyautogui.press('tab')
            pyautogui.sleep(4)
            pyautogui.typewrite(accounts[i].proxy.paasword , interval=1)
            pyautogui.sleep(4)
            pyautogui.press('enter')     
            pyautogui.sleep(8)
            driver.get(link)
            print("entering user name and pass")
            pyautogui.sleep(5)

            print("done")                   
            pyautogui.sleep(10)
            state = self.rate(driver , number_stars , rates[0] , accounts[i] , number_rates , i)
            if state == "Done":
                # driver.close()
                time.sleep(3)
            time.sleep(delay_value)

    def rate(self , driver , number_stars , content_rate , account , number_all_rates , number_rate_id):
        
            # <button role="tab" class="hh2c6 G7m0Af" aria-label="Reviews for İstanbul Üniversitedi Dİş Hekimliği Fakültesi Vezneciler Klinikleri" aria-selected="true" data-tab-index="1" jsaction="pane.wfvdle4tabs.tabClick; mousedown:pane.wfvdle4tabs.dragTabs; focus:pane.wfvdle4tabs.focus" jslog="145620; track:click;" style="flex: 0 0 calc(33.3333%);"><div class="EIgkw OyjIsf"></div><div class="LRkQ2"><div class="G4Y5Vc OyjIsf"></div><div class="Gpq6kf fontTitleSmall">Reviews</div><div class="a52Cae"></div></div></button>
            WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((By.TAG_NAME, "body")))
            pyautogui.sleep(9)
            print("Page fully loaded!")
            tabs = driver.find_elements(By.CSS_SELECTOR , '[role="tab"]')
            for item in tabs:
                if 'Reviews' in item.get_attribute('aria-label'):
                    item.click()
                    break
            pyautogui.sleep(5)
            element = driver.find_element(By.CSS_SELECTOR, '[aria-label="Write a review"]').click()
            pyautogui.sleep(5)
            pyautogui.press("tab")
            pyautogui.press("enter")
            for i in range(number_stars):
                pyautogui.press("tab")
            pyautogui.press("enter")
            try:
                pyautogui.sleep(3)
                x , y = pyautogui.locateCenterOnScreen("./Rate/Services/textarea.PNG" , confidence=.7)
                pyautogui.click(x , y)
                pyautogui.sleep(3)
                pyautogui.typewrite(content_rate , interval=.3)
                pyautogui.sleep(1)
                x , y = pyautogui.locateCenterOnScreen("./Rate/Services/postbtn.PNG" , confidence=.7)
                pyautogui.click(x , y)
            except Exception as e:
                print(e)
            
            # view = driver.find_element(By.NAME , 'goog-reviews-write-widget')
            # view.find_element(By.CSS_SELECTOR , '[aria-label="Learn more about writing reviews on Google"]').click()
            # pyautogui.sleep(8)
            # click(WIDTH / 2, HEIGHT / 2)
            # try:                            
            #     view.find_elements(By.CSS_SELECTOR , f'[data-rating="{str(number_stars)}"]')[0].click()
            # except:
            #     view.find_element(By.CSS_SELECTOR , f'[data-rating="{str(number_stars)}"]').click()
            # pyautogui.sleep(8)
            # element = view.find_element(By.TAG_NAME, 'textarea')
            # self.enter_data_in_field(element , content_rate)
            # element = view.find_element(By.CSS_SELECTOR, '[class="VfPpkd-LgbsSe VfPpkd-LgbsSe-OWXEXe-k8QpJ VfPpkd-LgbsSe-OWXEXe-dgl2Hf nCP5yc AjY5Oe DuMIQc LQeN7"]').click()
            RateLog.objects.create(
                Link = driver.current_url,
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