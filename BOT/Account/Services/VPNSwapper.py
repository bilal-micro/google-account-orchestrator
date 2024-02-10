import pyautogui

class Swapper():
    vpns = [
        ["X-VPN" , "x_vpn_logo.PNG" , "x_vpn_btn.PNG" , "x_vpn_dis_btn.PNG"],
        ["Proton-VPN" , "proton_vpn_logo.PNG" , "proton_vpn_btn.PNG" , "proton_vpn_dis_btn.PNG"],
        ["TunnelBear-VPN" , "tunnel_bear_vpn_logo.PNG" , "tunnel_bear_vpn_btn.PNG" , "tunnel_bear_vpn_dis_btn.PNG"],
    ]
    current_vpn = ""
    def __init__(self) -> None:
        pass
    # value random vpn from 0 to 2
    def VPN(self , random_vpn):
        selected_vpn = self.vpns[random_vpn]
        if self.current_vpn is not None :
            res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[3]}", confidence=.8)
            pyautogui.click(res)
            pyautogui.sleep(5)

        self.current_vpn = selected_vpn[0]
        res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[1]}", confidence=.8)
        pyautogui.click(res)
        pyautogui.sleep(5)
        res = pyautogui.locateCenterOnScreen(f"./Account/VPNs/{selected_vpn[2]}", confidence=.8)
        pyautogui.click(res)   
        pyautogui.sleep(10)
        return "SWAPPED"