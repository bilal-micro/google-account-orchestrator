import os
import random
import time

import requests
from sms_activate.models import Number

API_URL = os.environ.get(
    "SMS_ACTIVATE_BASE_URL",
    "https://api.sms-activate.org/stubs/handler_api.php",
)
REQUEST_TIMEOUT = 30


class SMS():
    token_sms = ""
    countries = [
        {'region': 'Russia', 'code': 0},
        {'region': 'Chilie', 'code': 151},
        {'region': 'Philipenes', 'code': 4},
        {'region': 'Indonisia', 'code': 6},
        {'region': 'England', 'code': 16},
        {'region': 'Thailand', 'code': 52},
        {'region': 'India', 'code': 22},
        {'region': 'Malysia', 'code': 7},
    ]
    allowed_number = 0
    access_ids = []

    def __init__(self, token, number_quant):
        self.token_sms = token
        self.allowed_number = number_quant
        self.access_ids = []

    def _request(self, **params):
        params["api_key"] = self.token_sms
        response = requests.post(API_URL, data=params, timeout=REQUEST_TIMEOUT)
        return response.text.strip()

    def get_number(self, proxy_used):
        while True:
            if self.allowed_number <= 0:
                return "OUT OF NUMBER"
            country = self.countries[random.randint(0, len(self.countries) - 1)]
            try:
                text = self._request(
                    action="getNumber",
                    service="go",
                    country=country['code'],
                    verification="false",
                )
            except requests.RequestException:
                return "ERROR"
            if "NO_BALANCE" in text:
                return "NO FUNDS"
            if not text.startswith("ACCESS_NUMBER"):
                return "ERROR"
            data = text.split(":")
            if len(data) < 3:
                return "ERROR"
            access_id = data[2]
            self.access_ids.append(access_id)
            Number.objects.create(
                phoneNumber=data[1],
                access_id=access_id,
                country=country['region'],
            ).save()
            return f"{data[1]}:{access_id}"

    def cancelActivation(self, phone, access_id):
        try:
            return self._request(action="setStatus", status=8, id=access_id, forward="")
        except requests.RequestException:
            return "ERROR"

    def cancelAll(self):
        counter = 0
        attempts = 0
        max_attempts = max(1, len(self.access_ids) * 5)
        while len(self.access_ids) > counter and attempts < max_attempts:
            attempts += 1
            try:
                text = self._request(
                    action="setStatus",
                    status=8,
                    id=self.access_ids[counter],
                    forward="",
                )
            except requests.RequestException:
                counter += 1
                continue
            if "EARLY_CANCEL_DENIED" in text:
                time.sleep(125)
            else:
                counter += 1

    def getOTP(self, phone, access_id, max_polls=10, interval=5):
        otp = "WAIT"
        for _ in range(max_polls):
            try:
                text = self._request(action="getStatus", id=access_id)
            except requests.RequestException:
                time.sleep(interval)
                continue
            if "STATUS_OK" in text:
                parts = text.split(":")
                if len(parts) > 1:
                    otp = parts[1]
                    self.allowed_number = max(0, self.allowed_number - 1)
                    break
            time.sleep(interval)
        if otp == "WAIT":
            return "TIMEOUT"
        return otp

    def doneActivate(self, phone, access_id):
        try:
            return self._request(action="setStatus", status=6, id=access_id, forward="")
        except requests.RequestException:
            return "ERROR"
