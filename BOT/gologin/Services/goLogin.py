import os
import pathlib
import random

from Proxy.Services.proxy import proxy
from gologin.models import goLogin as module

from .gologin_lib import GoLogin_OBJ

BOT_DIR = pathlib.Path(__file__).resolve().parents[2]


class goLogin:
    useragent_used = []

    def __init__(self):
        row = module.objects.all().first()
        self.token = row.token if row and row.token else os.environ.get("GOLOGIN_API_TOKEN", "")
        self.proxy = proxy()

    def get_randrom_unique_useragent(self):
        with open(BOT_DIR / "Generator" / "Data" / "useragent.txt") as file:
            data = file.readlines()
        useragent = data[random.randint(0, len(data) - 1)]
        while useragent in self.useragent_used:
            useragent = data[random.randint(0, len(data) - 1)]
        return useragent

    def getToken(self):
        return self.token

    def getProfile(self, proxy_require, region):
        return self.profile_create(self.proxy.get_random_unique_proxy(region), self.get_randrom_unique_useragent(), proxy_require)

    def profile_create(self, proxy, user_agent, proxy_require):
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
        gl = GoLogin_OBJ({
            "token": self.token,
        })
        profile_id = gl.create({
            "name": 'profile',
            "browserType": "chrome",
            "os": 'win',
            "navigator": {
                "language": 'en-US',
                "userAgent": 'random',
                "resolution": 'random',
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
        profile = gl.getProfile(profile_id)
        return {'id': profile.get("id"), 'userAgent': user_agent, 'proxy': proxy}
