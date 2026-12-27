import os
import pathlib
import time

import pyautogui
import requests

BOT_DIR = pathlib.Path(__file__).resolve().parents[2]
VPN_ASSETS_DIR = pathlib.Path(
    os.environ.get("VPN_ASSETS_DIR", str(BOT_DIR / "VPN" / "Services" / "VPNs"))
)


class Swapper():
    pub_ip = ""
    vpns = [
        ["X-VPN" , "x_vpn_logo.PNG" , "x_vpn_btn.PNG" , "x_vpn_dis_btn.PNG" , '4'],
        #["Proton-VPN" , "proton_vpn_logo.PNG" , "proton_vpn_btn.PNG" , "proton_vpn_dis_btn.PNG" , '4'],
        # ["TunnelBear-VPN" , "tunnel_bear_vpn_logo.PNG" , "tunnel_bear_vpn_btn.PNG" , "tunnel_bear_vpn_dis_btn.PNG"],
    ]
    current_vpn = None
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
        if self.current_vpn is not None:
            res = pyautogui.locateCenterOnScreen(str(VPN_ASSETS_DIR / self.close_vpn), confidence=.7)
            pyautogui.click(res)
            pyautogui.sleep(5)

        print(selected_vpn)
        pyautogui.sleep(5)
        res = pyautogui.locateCenterOnScreen(str(VPN_ASSETS_DIR / selected_vpn[2]), confidence=.8)
        pyautogui.click(res)
        pyautogui.sleep(10)
        ip = self.get_public_ip()
        print(self.pub_ip)
        attempts = 0
        while (self.pub_ip == ip or ip is None or ip == "") and attempts < 30:
            try:
                print("started")
                time.sleep(4)
                ip = self.get_public_ip()
                print(ip)
            except Exception:
                pass
            attempts += 1

        self.current_vpn = selected_vpn[0]
        self.close_vpn = selected_vpn[3]
        self.current_id = selected_vpn[4]
        return "SWAPPED"

    def get_public_ip(self):
        try:
            response = requests.get('https://api.ipify.org', timeout=15)
            if response.status_code == 200:
                return response.text
            else:
                return None
        except Exception:
            return None
