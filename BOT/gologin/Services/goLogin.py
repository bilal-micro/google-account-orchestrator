from .gologin_lib import GoLogin_OBJ
from gologin.models import goLogin as module
import random
from Proxy.Services.proxy import proxy

class goLogin:
    def __init__(self):
        self.token = module.objects.all().first().token
        self.proxy = proxy()

    def get_randrom_unique_useragent(self):
        file = open("./Account/Data/useragent.txt")
        data = file.readlines()
        useragent = data[random.randint(0 , len(data) - 1)]
        while useragent in self.useragent_used:
            useragent = data[random.randint(0 , len(data) - 1)]
        return useragent
    
    def getToken(self):
        return self.token
    
    def getProfile(self):
        return self.profile_create(self.proxy.get_random_unique_proxy() , self.get_randrom_unique_useragent())

    def profile_create(self , proxy , user_agent):
        use_proxy = False
        ip = "" 
        port = "" 
        user = "" 
        password = ""
        if proxy:
            ip = proxy.IP
            port = proxy.Port
            user = proxy.userName
            password = proxy.paasword
            use_proxy = True
        print(self.token)
        gl = GoLogin_OBJ({
            "token": self.token,
            })
        profile_id = gl.create({
            "name": 'profile_mac',
            "browserType": "chrome",
            "orbita_version" : "114",
            "os": 'win',
            "navigator": {
                "language": 'en-US',
                "userAgent": user_agent, # Your userAgent (if you don't want to change, leave it at 'random')
                "resolution": 'random', # Your resolution (if you want a random resolution - set it to 'random')
                "platform": 'win64',
            },
            "timezone": {
                "enabled": True,
                "fillBasedOnIp": True,
                "timezone": "string"
            },
            'proxyEnabled': use_proxy, 
            'proxy': {
                'mode': 'socks5',
                'host': f'{ip}',
                'port': f'{port}',
                'username': f'{user}',
                'password': f'{password}',
            },
            "audioContext": {
                "mode": "off"
            },
            "canvas": {
                "mode": "off"
            },
            "fonts": {
                "families": [
                    "string"
                ],
                "enableMasking": True,
                "enableDomRect": True
            },
            "mediaDevices": {
                "videoInputs": 0,
                "audioInputs": 0,
                "audioOutputs": 0,
                "enableMasking": False
            },
            "webRTC": {
                "mode": "alerted",
                "enabled": True,
                "customize": True,
                "localIpMasking": False,
                "fillBasedOnIp": True,
                "publicIp": "string",
                "localIps": [
                    "string"
                ]
            },
            "webGL": {
                "mode": "noise"
            },
            "clientRects": {
                "mode": "noise"
            },
            "webGLMetadata": {
                "mode": "mask",
                "vendor": "string",
                "renderer": "string"
            },
            "webglParams": [],
            "googleClientId": "string",
            "chromeExtensions": [],
            "folders": [],
        })
        print(profile_id)
        profile = gl.getProfile(profile_id)
        print('new profile name=', profile.get("id"))
        return {'id' : profile.get("id") , 'userAgent' : user_agent }
