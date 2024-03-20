import time
from sys import platform
from selenium import webdriver
from selenium.webdriver.common.by import By
import random
import secrets
import string
import requests
from Generator.models import Account
from Proxy.models import Proxy as proxies
import undetected_chromedriver as uc
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException , ElementNotInteractableException
import pyautogui 
from sms_activate.Services.SMSPVA import SMS
from gologin.Services.goLogin import goLogin
from gologin.Services.gologin_lib import GoLogin_OBJ
from Proxy.Services.proxy import proxy
import pathlib
import os
# from .mechanizm import IamHuman
class generator:
    token_sms = "***REMOVED***"
    allowed_number = 0
    random_proxy = None
    useragent_used = []
    sms = None
    WIDTH, HEIGHT = pyautogui.size()

    # mechanizm = IamHuman()

    def __init__(self , allowed_number , proxy_require , vpn_require , delay_value):
        self.vpn_require = vpn_require
        self.delay_value = delay_value
        self.allowed_number = allowed_number
        self.proxy_require = proxy_require
        self.sms = SMS(self.token_sms , allowed_number)
        self.gologin = goLogin()
        self.proxy = proxy()
        
    def get_random_name(self):
        name = open("./Generator/Data/names.txt" , 'r')
        data = name.readlines()
        fname = data[random.randint(0 , 999)]
        return fname
    
    def get_random_email(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(7))
        return random_string

    def get_random_pass(self):
        characters = string.ascii_letters + string.digits
        random_string = ''.join(secrets.choice(characters) for _ in range(random.randint(8 , 12)))
        return random_string

    def generate(self , number_accounts):
        # if not self.proxy_require and self.vpn_require:
        #     while swap_State != "SWAPPED":
        #         pass

        for id in range(number_accounts): 
            profile_data = self.gologin.getProfile(self.proxy_require , "random")

            if self.proxy_require:
                self.random_proxy = profile_data['proxy']
            print(self.random_proxy)

            print(profile_data)
            chrome_options = webdriver.ChromeOptions()   
            email = self.get_random_email()

            # debugger_address = gl.start()
            # chrome_options.add_experimental_option("debuggerAddress", debugger_address)

            chrome_user_data_directory = f"{pathlib.Path().resolve()}\\Generator\\Data\\accounts_data\\{email}"
            if not os.path.exists(chrome_user_data_directory):
                os.makedirs(chrome_user_data_directory)
            chrome_options.add_argument("--user-data-dir=" + chrome_user_data_directory)
            chrome_options.add_argument("--window-size=1024,800")
            # print(f'--proxy-server=socks5://{self.random_proxy.IP}:{self.random_proxy.Port}')
            chrome_options.add_argument(f'--proxy-server=http://{self.random_proxy.IP}:{self.random_proxy.Port}')
            chrome_options.add_argument('--no-sandbox')
            driver = uc.Chrome(driver_executable_path=f"{pathlib.Path().resolve()}\\chromedriver1.exe",options=chrome_options, version_main = 122)
            self.activat()
            time.sleep(4)
            driver.get("https://google.com/")
            print("heere1")
            if self.proxy_require and self.random_proxy.userName is not None:
                print("entering user name and pass")
                self.activat()
                pyautogui.typewrite(self.random_proxy.userName , interval=.5)
                time.sleep(1)
                pyautogui.press('tab')
                time.sleep(1)
                pyautogui.typewrite(self.random_proxy.paasword , interval=.5)
                time.sleep(1)
                pyautogui.press('enter')     
                print("done")       
            time.sleep(5)
            state = "working"
            while driver:
                # try:
                if self.random_proxy:
                    state = self.enter_data(driver , self.random_proxy , profile_data['userAgent'] , email , email)
                else:
                    state = self.enter_data(driver , None , profile_data['userAgent'] , email , email)
                # except:pass
                if "working" not in state :
                    break
            if 'state' == "Done":
                # driver.close()
                self.proxy.done_use_proxy(self.random_proxy)
        
                time.sleep(3) 
            # elif state == "SWAPPED":pass
            #     # driver.close()
            # elif state == "Error":pass
            #     # driver.close()
            # elif "OUT" in state:pass
            #     # driver.close()
            else:
                print(state)
                while driver:
                    pass
            time.sleep(self.delay_value)

    def enter_data(self , driver , proxy_used , user_agent , email , id):
        self.activat()
        if self.checkLoaded(driver):
            while "sign" not in driver.current_url:
                try:
                    driver.find_element(By.ID , 'L2AGLb').click()
                except Exception as ex:
                    print("no accept cookies")
                    break
        time.sleep(3)
        driver.find_element(By.CSS_SELECTOR , ".gb_Ba.gb_md.gb_Od.gb_me").click()
        time.sleep(3)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        if self.checkLoaded(driver):
            while "signin" in driver.current_url:
                try:
                    self.activat()
                    time.sleep(1)
                    driver.find_element(By.CSS_SELECTOR , '[role="combobox"]').click()
                    time.sleep(4)
                    driver.find_element(By.CSS_SELECTOR , '[data-value="en-US"]').click()
                    time.sleep(2)
                    if "Sign in" in driver.find_elements(By.TAG_NAME , "h1")[0].text:
                        break
                except Exception as ex:
                    print("Trying change language")
            try:
                try:
                    driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.BqKGqe.eR0mzb.TrZEUc.J7pUA").click()
                except:
                    driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.FliLIb.uRo0Xe.TrZEUc.Xf9GD").click()
                time.sleep(3)
                try:
                    driver.find_element(By.CSS_SELECTOR , ".gNVsKb.G3hhxb.VfPpkd-StrnGf-rymPhb-ibnC6b").click()
                except:
                    driver.find_element(By.CSS_SELECTOR , ".G3hhxb.VfPpkd-StrnGf-rymPhb-ibnC6b").click()
            except:pass

        self.activat()
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        genders = ["Female" , 'Male']
        fname = self.get_random_name()
        time.sleep(4)
        #name url
        if self.checkLoaded(driver):
            while "name" in driver.current_url:
                element = driver.find_element(By.ID , 'firstName')
                self.enter_data_in_field(element , fname)
                element = driver.find_element(By.ID , 'lastName')
                self.enter_data_in_field(element , self.get_random_name())
                self.clickNext(driver)
        if 'good' not in self.checkError(driver.current_url):
            return 'Error'        
        time.sleep(4)
        self.activat()
        #birthdaygender url
        if self.checkLoaded(driver):
            while "birthdaygender" in driver.current_url:
                year = random.randint(2000 , 2005)
                time.sleep(8)
                element = driver.find_element(By.ID , 'gender')
                Select(element).select_by_visible_text(genders[random.randint(0 , 1)])
                time.sleep(1 * random.randint(1 , 3))
                element = driver.find_element(By.ID , 'month')
                Select(element).select_by_visible_text(months[random.randint(0 , 11)])
                time.sleep(1 * random.randint(1 , 3))
                element = driver.find_element(By.ID , 'day').send_keys(random.randint(1 , 25)) 
                time.sleep(1 * random.randint(1 , 3))
                element = driver.find_element(By.ID , 'year').send_keys(year)
                time.sleep(1 * random.randint(1 , 3))
                self.clickNext(driver)
        if 'good' not in self.checkError(driver.current_url):
            return 'Error'
        time.sleep(6)
        #email select section
        passw = self.get_random_pass()
        url = driver.current_url
        email = f"{fname}{year}{id}"
        self.activat()
        # username
        timer = 0 
        if self.checkLoaded(driver):
            while "username" in driver.current_url and "password" not in driver.current_url:
                timer+=1
                if timer > 5: 
                    driver.refresh()
                    timer = 0
                try:
                    element = driver.find_element(By.NAME , 'Username')
                    self.enter_data_in_field(element , f"{email}")
                    #element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
                except NoSuchElementException:
                    print("Trying to select email")
                    time.sleep(5)
                    try:
                        elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[0]
                        elements.click()
                        try:
                            email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb')
                        except:
                            email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d')
                    except:
                        elements = driver.find_elements(By.CSS_SELECTOR ,'.sfqPrd.rBUW7e')
                        elements.click()
                        try:
                            email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
                        except:
                            email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
                    time.sleep(2)  
                    # element = driver.find_element(By.NAME , 'Username')
                    # self.enter_data_in_field(element , f"{fname}{year}{email}@gmail.com")
                    # element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
                except ElementNotInteractableException:
                    print("Trying to select email")
                    time.sleep(5)
                    try:
                        elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[1]
                        elements.click()
                        try:
                            email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
                        except:
                            email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
                            
                    except:
                        elements = driver.find_elements(By.CSS_SELECTOR ,'.sfqPrd.rBUW7e')[1]
                        elements.click()
                        try:
                            email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
                        except:
                            email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
                    time.sleep(2)  
                    # element = driver.find_element(By.NAME , 'Username')
                    # self.enter_data_in_field(element , f"{fname}{year}{email}")
                    # element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
                self.clickNext(driver)
        acc = Account.objects.create(
            userName = fname,
            password = passw,
            email = f"{email}@gmail.com",
            cookies = driver.get_cookies(),
            proxy = proxy_used,
            useragent = user_agent,
        )
        acc.save()
        self.activat()
        # password
        if self.checkLoaded(driver):
            while "password" in driver.current_url:
                try:
                    element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[0]
                    self.enter_data_in_field(element , passw)            
                except:pass
                try:
                    element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[1]
                    self.enter_data_in_field(element , passw)    
                except:pass
                self.clickNext(driver)
        if 'good' not in self.checkError(driver.current_url):
            return 'Error'
        time.sleep(6)


        # driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
        # driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        # driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
        # driver.find_element(By.CSS_SELECTOR , '[type="button"]').click()

        self.activat()
        #PhoneNumber section
        if self.checkLoaded(driver):
            while "phone" in driver.current_url:
                element = driver.find_element(By.ID , 'phoneNumberId')
                element.clear()
                if self.allowed_number == 0:
                    return "OUT OF Number"
                number = self.sms.get_number(proxy_used)
                if ":" in number:
                    number = number.split(':')
                    self.enter_data_in_field(element , f"+{number[1]}")    
                    self.clickNext(driver)
                    time.sleep(5)

                    try:
                        try:
                            driver.find_element(By.CSS_SELECTOR , '.Ekjuhf.Jj6Lae')
                        except:
                            driver.find_element(By.CSS_SELECTOR , '.o6cuMc.Jj6Lae')
                        time.sleep(2 * random.randint(2 , 9))
                        # self.sms.cancelActivation(number[1] , number[0])
                    except:
                        break   
                elif "NO FUNDS" in number:
                    self.sms.cancelAll()
                
            otp = ""
            while True:
                time.sleep(125)
                print("timer done")
                otp = self.sms.getOTP(number[1] , number[0])
                print(otp)
                if "WAIT" not in otp:
                    self.sms.doneActivate(number[1] , number[0])
                    break
                try:
                    back_btn = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.BqKGqe.eR0mzb.TrZEUc').click()
                except:
                    back_btn = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.uRo0Xe.TrZEUc.lw1w4b').click()
                while True:
                    self.sms.cancelActivation(number[1] , number[0])
                    element = driver.find_element(By.ID , 'phoneNumberId')
                    element.clear()
                    number = self.sms.get_number(proxy_used)
                    if ":" in number:
                        number = number.split(':')
                        self.enter_data_in_field(element , f"+{number[1]}")    
                        self.clickNext(driver)
                        time.sleep(5)
                        try:
                            try:
                                driver.find_element(By.CSS_SELECTOR , '.Ekjuhf.Jj6Lae')
                            except:
                                driver.find_element(By.CSS_SELECTOR , '.o6cuMc.Jj6Lae')
                            time.sleep(2 * random.randint(2 , 9))
                            # self.sms.cancelActivation(number[1] , number[0])
                        except:
                            break  

                    elif "NO FUNDS" in number:
                        self.sms.cancelAll()

                    



            code = driver.find_element(By.ID , 'code')
            code.clear()
            code.send_keys(otp)
            time.sleep(.4 * random.randint(1 , 4))
            self.clickNext(driver)
        if 'good' not in self.checkError(driver.current_url):
            return 'Error'
        #Accept Terms
        #addrecoveryemail
        #confirmation
        #termsofservice 
        url = driver.current_url
        if self.checkLoaded(driver):
            while "addrecoveryemail" in url:
                try:
                    driver.find_elements(By.CSS_SELECTOR , '[type="button"]')[0].click()      
                except:break

            # if "Accept" in url or "terms" in url:

            return "Done"
            
        if self.checkLoaded(driver):
            while "confirmation" in url:
                try:
                    driver.find_element(By.CSS_SELECTOR , '[type="button"]').click()      
                except:break
        if 'good' not in self.checkError(driver.current_url):
            return 'Error'
        self.activat()
        time.sleep(5)
        acc.verfied = True
        acc.use_data = id
        acc.save()
        if self.proxy_require:
            proxy_used.verfied = True
            proxy_used.save()
        # try:
        #     driver.find_element(By.CSS_SELECTOR , '[type="button"]').click()      
        # except:pass
        # try:
        #     driver.find_element(By.CSS_SELECTOR , '[type="button"]').click()      
        # except:pass
        # try:
        #     driver.find_element(By.CSS_SELECTOR , '[jsaction="click:DKv26d;RXQi4b:.CLIENT;TGB85e:.CLIENT"]').click()      
        # except:pass  
        # try:
        #     driver.find_elements(By.CSS_SELECTOR , '[jsaction="click:cOuCgd; mousedown:UX7yZ; mouseup:lbsD7e; mouseenter:tfO1Yc; mouseleave:JywGue; touchstart:p6p2H; touchmove:FwuNnf; touchend:yfqBxc; touchcancel:JMtRjd; focus:AHmuwe; blur:O22p3e; contextmenu:mg9Pef;mlnRJb:fLiPzd;"]')[1].click()      
        # except:pass 
        # try:
        #     driver.find_elements(By.CSS_SELECTOR , '[jsaction="click:cOuCgd; mousedown:UX7yZ; mouseup:lbsD7e; mouseenter:tfO1Yc; mouseleave:JywGue; touchstart:p6p2H; touchmove:FwuNnf; touchend:yfqBxc; touchcancel:JMtRjd; focus:AHmuwe; blur:O22p3e; contextmenu:mg9Pef;mlnRJb:fLiPzd;"]')[1].click()      
        # except:pass  
        # try:
        #     driver.find_elements(By.CSS_SELECTOR , '[jsaction="click:cOuCgd; mousedown:UX7yZ; mouseup:lbsD7e; mouseenter:tfO1Yc; mouseleave:JywGue; touchstart:p6p2H; touchmove:FwuNnf; touchend:yfqBxc; touchcancel:JMtRjd; focus:AHmuwe; blur:O22p3e; contextmenu:mg9Pef;mlnRJb:fLiPzd;"]')[0].click()      
        # except:pass  
        # try:
        #     pyautogui.press("enter")
        #     time.sleep(5)
        #     try:
        #         item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        #     except:pass
        #     try:
        #         item = driver.find_element(By.ID , "selectioni8").click()
        #         item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        #     except:
        #         pass
        #     time.sleep(3)
        #     try:
        #         item = driver.find_element(By.ID , "selectionc3").click()
        #         item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        #     except:
        #         pass
        #     time.sleep(3)
        #     try:
        #         item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        #     except:
        #         pass
        #     time.sleep(3)
        #     try:
        #         item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
        #     except:
        #         pass   

        #     try:
        #         pyautogui.locateCenterOnScreen("./Generator/media/Error.PNG" , confidence=.8)
        #     except:pass 
        # except NoSuchElementException:
        #     return "Not Done"




        return 'Done'

    def checkError(self , url):
        if "Error" in url:
            return "Error"
        if "error" in url:
            return "Error"
        try:
            pyautogui.locateCenterOnScreen("./Generator/media/Error.PNG" , confidence=.8)
            return "Error"
        except:pass
        return 'good'
    def clickNext(self , driver):
        try:
            try:
                driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
            except:
                driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
            pyautogui.press("enter" , presses=3 , interval=.5)
        except:
            print("maybe clicked , maybe not who knoW :|")
    def activat(self):
        pyautogui.click(self.WIDTH / 2, self.HEIGHT / 2)
    def checkLoaded(self , driver):
        try:
            WebDriverWait(driver, 15).until(EC.presence_of_all_elements_located((By.TAG_NAME, "body")))
            print("Page fully loaded!")
            return True            
        
        except Exception as e:
            print("Page load failed , Check ur connectio X(")

    # def username(self , driver):
    #     fname = self.get_random_name()
    #     element = driver.find_element(By.ID , 'firstName')
    #     self.enter_data_in_field(element , fname)
    #     element = driver.find_element(By.ID , 'lastName')
    #     self.enter_data_in_field(element , self.get_random_name())
    #     time.sleep(4)

    # def google(self , driver):
    #     try:
    #         driver.find_element(By.ID , 'L2AGLb').click()
    #     except:
    #         pass
    #     time.sleep(3)
    #     driver.find_element(By.CSS_SELECTOR , ".gb_Ba.gb_md.gb_Od.gb_me").click()
    #     time.sleep(3)
    #     try:
    #         driver.find_element(By.CSS_SELECTOR , '.VfPpkd-TkwUic').click()
    #         time.sleep(2)
    #         driver.find_element(By.CSS_SELECTOR , '[data-value="en-US"]').click()
    #     except:pass
    #     time.sleep(2)
    #     try:
    #         driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.BqKGqe.eR0mzb.TrZEUc.J7pUA").click()
    #     except:
    #         driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.FliLIb.uRo0Xe.TrZEUc.Xf9GD").click()
    #     time.sleep(3)
    #     try:
    #         driver.find_element(By.CSS_SELECTOR , ".gNVsKb.G3hhxb.VfPpkd-StrnGf-rymPhb-ibnC6b").click()
    #     except:
    #         driver.find_element(By.CSS_SELECTOR , ".G3hhxb.VfPpkd-StrnGf-rymPhb-ibnC6b").click()

    # def birthdate_gender(self , driver):
    #     months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    #     genders = ["Female" , 'Male']        
    #     year = random.randint(2004 , 2008)
    #     time.sleep(8)
    #     element = driver.find_element(By.ID , 'gender')
    #     Select(element).select_by_visible_text(genders[random.randint(0 , 1)])
    #     time.sleep(1 * random.randint(1 , 3))
    #     element = driver.find_element(By.ID , 'month')
    #     Select(element).select_by_visible_text(months[random.randint(0 , 11)])
    #     time.sleep(1 * random.randint(1 , 3))
    #     element = driver.find_element(By.ID , 'day').send_keys(random.randint(1 , 25)) 
    #     time.sleep(1 * random.randint(1 , 3))
    #     element = driver.find_element(By.ID , 'year').send_keys(year)
    #     time.sleep(1 * random.randint(1 , 3))

    # def emailF(self , driver , email):
    #     try:
    #         element = driver.find_element(By.NAME , 'Username')
    #         self.enter_data_in_field(element , f"{email}")
    #         #element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
    #     except NoSuchElementException:
    #         print("HERE ")
    #         try:
    #             elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[0]
    #             elements.click()
    #             try:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb')
    #             except:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d')
    #         except:
    #             elements = driver.find_elements(By.CSS_SELECTOR ,'.sfqPrd.rBUW7e')
    #             elements.click()
    #             try:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
    #             except:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
    #         time.sleep(2)  
    #         # element = driver.find_element(By.NAME , 'Username')
    #         # self.enter_data_in_field(element , f"{fname}{year}{email}@gmail.com")
    #         # element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
    #     except ElementNotInteractableException:
    #         print("HERE ")
    #         try:
    #             elements = driver.find_elements(By.CSS_SELECTOR ,'.BudEQ.rBUW7e')[1]
    #             elements.click()
    #             try:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
    #             except:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
                    
    #         except:
    #             elements = driver.find_elements(By.CSS_SELECTOR ,'.sfqPrd.rBUW7e')[1]
    #             elements.click()
    #             try:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.d3GVvd.jGAaxb').text
    #             except:
    #                 email = elements.find_element(By.CSS_SELECTOR , '.dJVBl.wIAG6d').text
    #         time.sleep(2)  
    #         # element = driver.find_element(By.NAME , 'Username')
    #         # self.enter_data_in_field(element , f"{fname}{year}{email}")
    #         # element = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b').click()     
    #     return email
    
    # def password(self , driver , passw):
    #     time.sleep(6)

    #     element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[0]
    #     self.enter_data_in_field(element , passw)            
        
    #     element = driver.find_elements(By.CSS_SELECTOR , '.whsOnd.zHQkBf')[1]
    #     self.enter_data_in_field(element , passw)   

    # def phoneNumber(self , driver):
    #     try:
    #         while True:
    #             element = driver.find_element(By.ID , 'phoneNumberId')
    #             element.clear()
    #             if self.allowed_number == 0:
    #                 return "OUT OF Number"
    #             number = self.sms.get_number(proxy_used)
    #             if "SWAPPED" in number and self.vpn_require and not self.proxy_require:
    #             else:
    #                 number = number.split(':')
    #             self.enter_data_in_field(element , f"+{number[1]}")    

    #             try:
    #                 driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
    #             except:
    #                 driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #             pyautogui.press("enter" , presses=3 , interval=.5)
    #             time.sleep(5)

    #             try:
    #                 try:
    #                     driver.find_element(By.CSS_SELECTOR , '.Ekjuhf.Jj6Lae')
    #                 except:
    #                     driver.find_element(By.CSS_SELECTOR , '.o6cuMc.Jj6Lae')
    #                 time.sleep( 2 * 61)
    #                 self.sms.cancelActivation(number[1] , number[0])
    #             except:
    #                 break   

    #         otp = ""
    #         while True:
    #             time.sleep( 2 * 61)
    #             print("timer done")
    #             otp = self.sms.getOTP(number[1] , number[0])
    #             print(otp)
    #             if b"WAIT" not in otp:
    #                 self.sms.doneActivate(number[1] , number[0])
    #                 break
    #             try:
    #                 back_btn = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.BqKGqe.eR0mzb.TrZEUc').click()
    #             except:
    #                 back_btn = driver.find_element(By.CSS_SELECTOR , '.VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.ksBjEc.lKxP2d.LQeN7.uRo0Xe.TrZEUc.lw1w4b').click()
    #             while True:
    #                 self.sms.cancelActivation(number[1] , number[0])
    #                 element = driver.find_element(By.ID , 'phoneNumberId')
    #                 element.clear()
    #                 number = self.sms.get_number(proxy_used).split(':')
    #                 self.enter_data_in_field(element , f"+{number[1]}")    

    #                 try:
    #                     driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
    #                 except:
    #                     driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #                 pyautogui.press("enter" , presses=3 , interval=.5)
    #                 time.sleep(5)
    #                 try:
    #                     try:
    #                         driver.find_element(By.CSS_SELECTOR , '.Ekjuhf.Jj6Lae')
    #                     except:
    #                         driver.find_element(By.CSS_SELECTOR , '.o6cuMc.Jj6Lae')
    #                     time.sleep( 2 * 61)
    #                     self.sms.cancelActivation(number[1] , number[0])
    #                 except:
    #                     break  



    #         code = driver.find_element(By.ID , 'code')
    #         code.clear()
    #         code.send_keys(otp)
    #         time.sleep(.4 * random.randint(1 , 4))
    #         try:
    #             driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.BqKGqe.Jskylb.TrZEUc.lw1w4b").click()
    #         except:
    #             driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         pyautogui.press("enter" , presses=3 , interval=.5)
    #     except Exception as ex:
    #         print(ex)
    
    # def terms(self , driver):
    #     try:
    #         pyautogui.press("enter")
    #         time.sleep(5)
    #         try:
    #             item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         except:pass
    #         try:
    #             item = driver.find_element(By.ID , "selectioni8").click()
    #             item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         except:
    #             pass
    #         time.sleep(3)
    #         try:
    #             item = driver.find_element(By.ID , "selectionc3").click()
    #             item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         except:
    #             pass
    #         time.sleep(3)
    #         try:
    #             item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         except:
    #             pass
    #         time.sleep(3)
    #         try:
    #             item = driver.find_element(By.CSS_SELECTOR , ".VfPpkd-LgbsSe.VfPpkd-LgbsSe-OWXEXe-k8QpJ.VfPpkd-LgbsSe-OWXEXe-dgl2Hf.nCP5yc.AjY5Oe.DuMIQc.LQeN7.qIypjc.TrZEUc.lw1w4b").click()
    #         except:
    #             pass   

    #         try:
    #             pyautogui.locateCenterOnScreen("./Generator/media/Error.PNG" , confidence=.8)
    #         except:pass 
    #     except NoSuchElementException:
    #         return "Not Done"
        
    def enter_data_in_field(self , element , data):
        for char in data :
            element.send_keys(char)
            time.sleep(.4 * random.randint(1 , 3))

    def clear_unverfied_accounts(self):
        accs = Account.objects.filter(verfied = False)
        for acc in accs:
            acc.delete()
