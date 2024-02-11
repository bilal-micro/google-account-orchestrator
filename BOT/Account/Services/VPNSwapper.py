import pyautogui
import time
import requests

class Swapper():
    pub_ip = ""
    vpns = [
        # ["X-VPN" , "x_vpn_logo.PNG" , "x_vpn_btn.PNG" , "x_vpn_dis_btn.PNG" , '3'],
        ["Proton-VPN" , "proton_vpn_logo.PNG" , "proton_vpn_btn.PNG" , "proton_vpn_dis_btn.PNG" , '4'],
        # ["TunnelBear-VPN" , "tunnel_bear_vpn_logo.PNG" , "tunnel_bear_vpn_btn.PNG" , "tunnel_bear_vpn_dis_btn.PNG"],
    ]
    current_vpn =   None
    close_vpn = None
    current_id = '0'
    def __init__(self) -> None:
        self.pub_ip = self.get_public_ip()
    # value random vpn from 0 to 2
    def VPN(self , random_vpn):
        selected_vpn = self.vpns[random_vpn]

        if self.current_id != '0':
            with pyautogui.hold('win'): 
                pyautogui.press([self.current_id])
        else:
            with pyautogui.hold('win'): 
                pyautogui.press([selected_vpn[4]])
        if self.current_vpn is not None :
            res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{self.close_vpn}", confidence=.7)
            pyautogui.click(res)
            pyautogui.sleep(5)

        print(selected_vpn)
        # res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[1]}", confidence=.7)
        # pyautogui.click(res)
        pyautogui.sleep(5)
        res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[2]}", confidence=.8)
        pyautogui.click(res)   
        pyautogui.sleep(10)
        ip = self.get_public_ip()
        print(self.pub_ip)
        while self.pub_ip == ip or ip == None or ip == "":
            try:
                print("started")
                time.sleep(4)
                ip = self.get_public_ip()
                print(ip)
                # res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[3]}", confidence=.7)
                # break
            except:
                pass

        self.current_vpn = selected_vpn[0]
        self.close_vpn = selected_vpn[3]
        self.current_id = selected_vpn[4]
        return "SWAPPED"

    def get_public_ip(self):
        try:
            response = requests.get('https://api.ipify.org')
            if response.status_code == 200:
                return response.text
            else:
                return None
        except:
            return None