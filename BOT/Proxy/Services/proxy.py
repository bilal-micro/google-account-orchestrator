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
            if acc or proxy.used:
                continue
            return proxy
        return None

    def done_use_proxy(self , proxy):
        if proxy is None:
            return
        proxy.used = True
        proxy.save()

    def get_random_proxy(self):
        random_proxy = None
        available = proxies.objects.checkVerfied()
        if len(available) > 1:
            random_proxy = available[random.randint(0 , len(available) - 1)]
        elif len(available) == 1:
            print("1 VERFY")
            random_proxy = available[0]

        if (random_proxy in self.proxy_used) or random_proxy is None:
            temp_proxies = proxies.objects.all()
            if len(self.proxy_used) > 0 and self.proxy_used[0] is not None:
                for item in self.proxy_used:
                    temp_proxies = temp_proxies.exclude(IP = item.IP)
            if len(temp_proxies) > 0:
                random_proxy = temp_proxies[random.randint(0 , len(temp_proxies) - 1)]
        self.proxy_used.append(random_proxy)
        if random_proxy is None:
            return None
        return [f"{random_proxy.IP}:{random_proxy.Port}" , random_proxy]
