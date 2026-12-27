import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from Generator.Services.generator import generator
from Proxy.models import Proxy
from Rate.Services.rate import RateCreator


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


class generteView():
    @staticmethod
    @login_required
    @ensure_csrf_cookie
    @require_GET
    def get(request):
        return render(request, "generating.html")

    @staticmethod
    @login_required
    @require_POST
    def post(request):
        try:
            data = json.loads(request.body or b"{}")
            number_allowed = int(data["number_allowed"])
            account_number = int(data["account_number"])
            use_proxy = bool(data["use_proxy"])
            use_vpn = bool(data["use_vpn"])
            ratio = int(data["ratio"])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            return _error(f"Invalid payload: {exc}")
        if ratio <= 0 or account_number <= 0 or number_allowed < 0:
            return _error("Invalid numeric values")

        min_day = 24 * 60
        delay_value = min_day / ratio
        generate = generator(number_allowed, use_proxy, use_vpn, delay_value)
        generate.generate(account_number)
        generate.clear_unverfied_accounts()
        return JsonResponse({"status": "ok"})


class RateView():
    @staticmethod
    @login_required
    @ensure_csrf_cookie
    @require_GET
    def get(request):
        return render(request, "rating.html", context={})

    @staticmethod
    @login_required
    @require_POST
    def post(request):
        data = request.POST
        try:
            rate_link = data["link"]
            number_traffic = int(data["number_traffic"])
            stars = int(data["stars"])
            ratio = int(data["timer"])
            uploaded = request.FILES["file"]
        except (KeyError, TypeError, ValueError) as exc:
            return _error(f"Invalid payload: {exc}")
        if ratio <= 0 or number_traffic <= 0:
            return _error("Invalid numeric values")

        contents = [line for line in uploaded.read().decode().split("\r\n") if line]
        if not contents:
            return _error("Empty content file")

        min_day = 24 * 60
        delay_value = min_day / ratio
        rate = RateCreator()
        rate.start_rate(
            link=rate_link,
            number_rates=number_traffic,
            number_stars=stars,
            contentRates=contents,
            delay_value=delay_value,
        )
        return JsonResponse({"status": "ok"})


@login_required
@ensure_csrf_cookie
@require_http_methods(["GET", "POST"])
def uploadProxy(request):
    if request.method == 'POST':
        uploaded = request.FILES.get('file')
        if not uploaded:
            return _error("Missing file")
        raw = uploaded.read().decode()
        created = 0
        for line in raw.split("\r\n"):
            line = line.strip()
            if not line:
                continue
            parts = line.split(":")
            if len(parts) < 4:
                return _error("Each proxy line must be IP:Port:user:pass")
            ip, port, user, passw = parts[:4]
            Proxy.objects.create(
                IP=ip,
                Port=port,
                userName=user,
                paasword=passw,
                unique_ip=True,
                region="random",
            )
            created += 1
        return JsonResponse({"status": "ok", "created": created})
    return render(request, "add_proxy.html")
