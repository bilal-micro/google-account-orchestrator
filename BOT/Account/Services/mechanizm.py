import pyautogui
import random
from selenium.webdriver.common.by import By
import time

class IamHuman():
    
    def __init__(self ) -> None:
        pass
    
    def starter(self, driver):
        self.driver = driver
        rand = random.randint(1 , 6)
        if rand == 1:
            return self.youtube()
        elif rand == 2:
            return self.youtube_random_video_like()
        elif rand == 3:
            return self.youtube_random_channel_subscripe()
        elif rand == 4:
            return self.gmail()
        elif rand == 5:
            return self.google_map_search()
        elif rand == 6:
            return self.google_search()
        
    def youtube(self):
        self.driver.get("youtube.com")
        pyautogui.sleep(5)
        res = pyautogui.locateCenterOnScreen(f"./Account/Services/mechnizms/loginBTN.png", confidence=.6)
        pyautogui.click(res) 
        pyautogui.sleep(4 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver
    
    def youtube_random_video_like(self): 
        self.driver.get("youtube.com")
        time.sleep(5)
        self.driver.find_element(By.CSS_SELECTOR , ".yt-simple-endpoint.focus-on-expand.style-scope.ytd-rich-grid-media").click()     
        time.sleep(5)
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/likeBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/signinLikebtn.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver
    
    def youtube_random_channel_subscripe(self):
        self.driver.get("youtube.com")
        time.sleep(5)
        self.driver.find_element(By.CSS_SELECTOR , ".yt-simple-endpoint.focus-on-expand.style-scope.ytd-rich-grid-media").click()     
        time.sleep(5)
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/subscribeBTN.PNG" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/signinLikebtn.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver
    
    def gmail(self):
        rand = random.randint(1 ,2)
        if rand == 1:
            self.driver.get("https://gmail.com/")
        else:
            self.driver.get("https://mail.google.com/")
        time.sleep(5)

        pyautogui.sleep(4 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver

    def google_map_search(self):
        rand = random.randint(1 ,2)
        if rand == 1:
            self.driver.get("https://www.google.com/maps")
        else:
            self.driver.get("https://maps.google.com/")
        time.sleep(5)

        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/googlemap/loginBTN.PNG" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver

    def google_search(self):
        self.driver.get("https://www.google.com/")
        time.sleep(5)
        pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/google/loginBTN.png" , confidence=.8))

        pyautogui.sleep(4 * random.randint(1 , 5))
        try:
            pyautogui.click(pyautogui.locateCenterOnScreen("./Account/mechnizms/youtube/anotheraccBTN.png" , confidence=.8))
        except:pass

        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/accountCreateBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))
        pyautogui.click(pyautogui.locateCenterOnScreen("./mechnizms/youtube/personaluseBTN.png" , confidence=.9))
        pyautogui.sleep(4 * random.randint(1 , 5))

        return self.driver
