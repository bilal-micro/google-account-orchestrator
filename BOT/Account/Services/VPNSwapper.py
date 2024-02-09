import pyautogui

class Swapper():
    def __init__(self) -> None:
        pass

    def VPN(self , logo_path , btn_path):
        res = pyautogui.locateCenterOnScreen(logo_path, confidence=.9)
        pyautogui.click(res)
        pyautogui.sleep(1)
        res = pyautogui.locateCenterOnScreen(btn_path, confidence=.9)
        pyautogui.click(res)   
        pyautogui.sleep(10)
        return "SWAPPED"