from Proxy.models import Proxy as proxies
import random
from Generator.models import Account

class proxy:
    random_proxy = None
    proxy_used = []
    def get_random_unique_proxy(self , region):
        all_proxy = proxies.objects.all().filter(region = region)
        accs = Account.objects.all()
        for proxy in all_proxy:
            acc = accs.filter(proxy = proxy)
            if acc or proxy.used:continue
            else:
                return proxy
    

    def done_use_proxy(self , proxy):
        proxy.used = True
        proxy.save()

    def get_random_proxy(self):
        random_proxy = None
        while proxies.objects.count() <= len(self.proxy_used):
            pass
        if(len(proxies.objects.all()) > 0):
            if len(proxies.objects.checkVerfied()) > 1:
                random_proxy = proxies.objects.checkVerfied()[random.randint(0 , len(proxies.objects.checkVerfied()) - 1)]
            elif len(proxies.objects.checkVerfied()) == 1:
                print("1 VERFY")
                random_proxy = proxies.objects.checkVerfied()[0]

            if (random_proxy in self.proxy_used) or random_proxy is None:
                temp_proxies = proxies.objects.all()
                print(self.proxy_used)
                if len(self.proxy_used) > 0 and self.proxy_used[0] is not None:
                    for item in self.proxy_used:
                        temp_proxies = temp_proxies.exclude(IP = item.IP)
                if len(temp_proxies) > 0:
                    random_proxy = temp_proxies[random.randint(0 , len(temp_proxies) - 1)]
        self.proxy_used.append(random_proxy)
        proxy = f"{random_proxy.IP}:{random_proxy.Port}"
        return [proxy , random_proxy]
    