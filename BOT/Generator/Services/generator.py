import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
import random
import secrets
import string
from Generator.models import Account
from Proxy.models import Proxy as proxies
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException , ElementNotInteractableException
import pyautogui
from VPN.Services.VPNSwapper import Swapper
from sms_activate.Services.SMSPVA import SMS
from gologin.Services.goLogin import goLogin
from .gologin_lib import GoLogin_OBJ
from Proxy.Services.proxy import proxy
# from .mechanizm import IamHuman
class generator:
    token_sms = "***REMOVED***"
    allowed_number = 0
    random_proxy = None
    useragent_used = []
    sms = None
    swapp = Swapper()
    gologin = goLogin()
    proxy = proxy()
    # mechanizm = IamHuman()

    def __init__(self , allowed_number , proxy_require , vpn_require):
        self.vpn_require = vpn_require
        self.allowed_number = allowed_number
        self.proxy_require = proxy_require
        self.sms = SMS(self.token_sms , allowed_number)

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
        if not self.proxy_require and self.vpn_require:
            swap_State = self.swapp.VPN()
            while swap_State != "SWAPPED":
                pass

        for id in range(number_accounts): 
            if self.proxy_require:
                self.random_proxy = self.proxy.get_random_unique_proxy()
            profile_data = self.gologin.getProfile()

            gl = GoLogin_OBJ({
                "token": self.gologin.getToken(),
                "profile_id": profile_data['id']
            })
            
            chrome_options = webdriver.ChromeOptions()   

            debugger_address = gl.start()
            chrome_options.add_experimental_option("debuggerAddress", debugger_address)
            chrome_options.add_argument('--no-sandbox')
            driver = webdriver.Chrome(options=chrome_options)

            time.sleep(2)

            if self.proxy_require and self.random_proxy.userName is not None:
                pyautogui.typewrite(self.random_proxy.userName)
                pyautogui.press('tab')
                pyautogui.typewrite(self.random_proxy.paasword)
                pyautogui.press('enter')            
            time.sleep(5)
            state = "working"
            while driver:
                try:
                    if self.random_proxy:
                        state = self.enter_data(driver , self.random_proxy , profile_data['userAgent'])
                    else:
                        state = self.enter_data(driver , None , profile_data['userAgent'])
                except:pass
                if "working" not in state :
                    break

            if state == "Done":
                driver.close()
                self.proxy.done_use_proxy(self.random_proxy)
                time.sleep(3) 
            elif state == "SWAPPED":
                driver.close()
            elif state == "Error":
                driver.close()
            elif "OUT" in state:
                driver.close()
            else:
                while driver:
                    pass
            time.sleep(1000)

    def enter_data(self , driver , proxy_used , user_agent):
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        genders = ["Female" , 'Male']
        fname = self.get_random_name()
        element = driver.find_element(By.ID , 'firstName')
        self.enter_data_in_field(element , fname)
        element = driver.find_element(By.ID , 'lastName')
        self.enter_data_in_field(element , self.get_random_name())
        time.sleep(2)
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/nextBTN.png" , confidence=.8))
        except:pass
        # driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div/div/div/button').click()
        time.sleep(8)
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
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/nextBTN.png" , confidence=.8))
        except:
            element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[2]/div/div/div/div/button').click()
        time.sleep(6)
        #email select section
        email = self.get_random_email()
        passw = self.get_random_pass()

        acc = Account.objects.create(
            userName = fname,
            password = passw,
            email = f"{email}@gmail.com",
            cookies = driver.get_cookies(),
            proxy = proxy_used,
            useragent = user_agent,
        )
        acc.save()
        try:
            driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/c-wiz/div[2]/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/button').click()
        except:pass
        try:
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{email}")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        except NoSuchElementException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            # pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createurownAcc.png" , confidence=.8))
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{email}@gmail.com")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        except ElementNotInteractableException:
            print("HERE ")
            elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[2].click()
            # pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createurownAcc.png" , confidence=.8))
            print(elements) 
            time.sleep(2)  
            element = driver.find_element(By.NAME , 'Username')
            self.enter_data_in_field(element , f"{email}")
            element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     

        time.sleep(6)
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[0]
        self.enter_data_in_field(element , passw)            
        
        element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[1]
        self.enter_data_in_field(element , passw)    
        element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
        time.sleep(8)
        try:
            pyautogui.locateCenterOnScreen("./Account/mechnizms/google/error.PNG" , confidence=.8)
            return "Error"
        except:pass

        #PhoneNumber section
        try:
            while True:
                element = driver.find_element(By.ID , 'phoneNumberId')
                if self.allowed_number == 0:
                    return "OUT OF Number"
                number = self.sms.get_number(proxy_used)
                if "SWAPPED" in number and self.vpn_require and not self.proxy_require:
                    return self.swapp.VPN(0)
                else:
                    number = number.split(':')
                self.enter_data_in_field(element , f"+{number[1]}")    
                element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
                try:
                    driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/div/div[2]/div[2]/div/text()')
                    time.sleep( 2 * 61)
                    self.sms.cancelActivation(number[1] , number[0])
                except:
                    break   
            otp = ""
            while True:
                time.sleep( 2 * 61)
                print("timer done")
                otp = self.sms.getOTP(number[1] , number[0])
                print(otp)
                if otp != "ACCESS_READY":
                    self.sms.doneActivate(number[1] , number[0])
                    break
                back_btn = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div[2]/div/div/button').click()
                while True:
                    self.sms.cancelActivation(number[1] , number[0])
                    element = driver.find_element(By.ID , 'phoneNumberId')
                    number = self.sms.get_number(proxy_used).split(':')
                    self.enter_data_in_field(element , f"+{number[1]}")    
                    element = driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[2]/div/div/div/div/button').click()     
                    try:
                        driver.find_element(By.XPATH , '/html/body/div[1]/div[1]/div[2]/div/div[2]/div/div/div[2]/div/div[1]/div/form/span/section/div/div/div[2]/div/div[2]/div[2]/div/text()')
                        time.sleep( 2 * 61)
                        self.sms.cancelActivation(number[1] , number[0])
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

    def clear_unverfied_accounts(self):
        accs = Account.objects.filter(verfied = False)
        for acc in accs:
            acc.delete()