import pyautogui
import random
from selenium.webdriver.common.by import By
import time

class IamHuman():
    
    def __init__(self ) -> None:
        pass
    
    def starter(self, driver):
        time.sleep(3)
        self.driver = driver
        rand = random.randint(1 , 6)
        print(rand)
        if rand == 1:
            return self.youtube()
        elif rand == 2:
             return self.youtube()
        elif rand == 3:
             return self.youtube()
        elif rand == 4:
            return self.youtube()
        elif rand == 5:
            return self.google_map_search()
        elif rand == 6:
            return self.google_search()
        else:
            return self.youtube()
    def youtube(self):
        time.sleep(10)
        self.driver.get("https://youtube.com")
        pyautogui.sleep(8)
        res = pyautogui.locateCenterOnScreen(f"./Account/mechnizms/youtube/loginBTN.png", confidence=.6)
        pyautogui.click(res) 
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createaccArabic.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/personalAccArb.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver
    
    def youtube_random_video_like(self): 
        time.sleep(5)
        self.driver.get("https://youtube.com")
        time.sleep(5)
        self.driver.find_element(By.CSS_SELECTOR , ".yt-simple-endpoint.focus-on-expand.style-scope.ytd-rich-grid-media").click()     
        time.sleep(5)
        pyautogui.scroll(-5) 
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/likeBTN.png" , confidence=.9))
        pyautogui.sleep(5 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/signinLikebtn.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.5))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.5))
        pyautogui.sleep(5 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.5))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver
    
    def youtube_random_channel_subscripe(self):
        time.sleep(5)
        self.driver.get("https://youtube.com")
        time.sleep(5)
        self.driver.find_element(By.CSS_SELECTOR , ".yt-simple-endpoint.focus-on-expand.style-scope.ytd-rich-grid-media").click()     
        time.sleep(5)
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/subscribeBTN.PNG" , confidence=.9))
        pyautogui.sleep(5 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/signinLikebtn.png" , confidence=.9))
        pyautogui.sleep(5 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(5 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver
    
    def gmail(self):
        time.sleep(10)
        rand = random.randint(1 ,2)
        if rand == 1:
            self.driver.get("https://gmail.com/")
        else:
            self.driver.get("https://mail.google.com/")
        time.sleep(5)

        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass
        
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createaccArabic.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/personalAccArb.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver

    def google_map_search(self):
        time.sleep(10)
        rand = random.randint(1 ,2)
        if rand == 1:
            self.driver.get("https://www.google.com/maps")
        else:
            self.driver.get("https://maps.google.com/")
        time.sleep(5)

        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/googlemap/loginBTN.PNG" , confidence=.7))
        pyautogui.sleep(5 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createaccArabic.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/personalAccArb.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver

    def google_search(self):
        time.sleep(10)        
        self.driver.get("https://www.google.com/")
        time.sleep(5)
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/loginBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/sigin.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/accountCreateBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/createaccArabic.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/personaluseBTN.png" , confidence=.8))
        except:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/personalAccArb.png" , confidence=.8))
        pyautogui.sleep(5 * random.randint(1 , 5))

        return self.driver
