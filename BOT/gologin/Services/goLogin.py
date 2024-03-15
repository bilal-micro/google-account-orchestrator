from .gologin_lib import GoLogin_OBJ
from gologin.models import goLogin as module
import random
from Proxy.Services.proxy import proxy

class goLogin:
    useragent_used = []
    def __init__(self):
        self.token = module.objects.all().first().token
        self.proxy = proxy()

    def get_randrom_unique_useragent(self):
        file = open("./Generator/Data/useragent.txt")
        data = file.readlines()
        useragent = data[random.randint(0 , len(data) - 1)]
        while useragent in self.useragent_used:
            useragent = data[random.randint(0 , len(data) - 1)]
        return useragent
    
    def getToken(self):
        return self.token
    
    def getProfile(self , proxy_require , region):
        return self.profile_create(self.proxy.get_random_unique_proxy(region) , self.get_randrom_unique_useragent() , proxy_require)

    def profile_create(self , proxy , user_agent , proxy_require):
        use_proxy = False
        ip = "" 
        port = "" 
        user = "" 
        password = ""
        if proxy and proxy_require:
            ip = proxy.IP
            port = proxy.Port
            user = proxy.userName
            password = proxy.paasword
            use_proxy = True
            print(proxy)
        print(self.token)
        gl = GoLogin_OBJ({
            "token": self.token,
            })
        profile_id = gl.create({
            "name": 'profile',
            "browserType": "chrome",
            "os": 'win',
            "navigator": {
                "language": 'en-US',
                "userAgent": 'random', # Your userAgent (if you don't want to change, leave it at 'random')
                "resolution": 'random', # Your resolution (if you want a random resolution - set it to 'random')
                "platform": 'win64',
            },
            'proxyEnabled': use_proxy, 
            'proxy': {
                'mode': 'http',
                'host': f'{ip}',
                'port': f'{port}',
                'username': f'{user}',
                'password': f'{password}',
            },
        })
        print(profile_id)
        profile = gl.getProfile(profile_id)
        print('new profile name=', profile.get("id"))
        return {'id' : profile.get("id") , 'userAgent' : user_agent , 'proxy' : proxy}
