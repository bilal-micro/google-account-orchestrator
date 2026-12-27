# 01 — Architecture & Services

> Read-only deep dive for `google-account-orchestrator` @ `e7bcd89`. Every symbol and endpoint below was verified from the repository. Secrets are redacted.

## 1. Application Composition

`BOT/core/settings.py` registers 8 third-party/Django apps plus 7 local apps:

```
jazzmin → admin → auth → contenttypes → sessions → messages → staticfiles
Proxy → Rate → app → Generator → VPN → gologin → sms_activate
```

| Local app | Models | Services | Operational role |
| --- | --- | --- | --- |
| `app` | none | views only | HTTP endpoints + operator UI |
| `Generator` | `Account`, `Category` | `generator.py`, `mechanizm.py` (unused), `generator_new.py` (stub) | Account creation workflow |
| `Proxy` | `Proxy` (+ `ProxyManager`) | `proxy.py` | Proxy pool allocation |
| `Rate` | `RateLog` | `rate.py` | Review submission workflow |
| `gologin` | `goLogin` | `goLogin.py`, `gologin_lib.py` | GoLogin API profile creation |
| `sms_activate` | `Number` | `SMSPVA.py` | SMS-Activate OTP lifecycle |
| `VPN` | `VPN` | `VPNSwapper.py` | Desktop VPN toggle (not wired into active flow) |

Entry points: `BOT/manage.py`, `BOT/core/wsgi.py` (`application`), `BOT/core/asgi.py` (`application`).

## 2. Dependency Graph (Static Call Edges)

```
app/views.py
 ├─ generteView.post ──► Generator.Services.generator.generator
 │                        ├─ Generator.Services.generator.generator.generate
 │                        │    ├─ gologin.Services.goLogin.goLogin.getProfile
 │                        │    │    ├─ Proxy.Services.proxy.proxy.get_random_unique_proxy
 │                        │    │    └─ GoLogin_OBJ.create / getProfile
 │                        │    ├─ undetected_chromedriver.Chrome
 │                        │    ├─ pyautogui (click/typewrite/press/locateCenterOnScreen)
 │                        │    └─ generator.enter_data
 │                        │         ├─ SMS.get_number / getOTP / doneActivate
 │                        │         │    └─ cancelActivation / cancelAll
 │                        │         ├─ Account.objects.create / save
 │                        │         ├─ Proxy.verfied / save
 │                        │         └─ checkError / checkLoaded / clickNext
 │                        │    └─ proxy.done_use_proxy (only if 'state' == "Done" — dead branch)
 │                        └─ generator.clear_unverfied_accounts
 ├─ RateView.post ──────► Rate.Services.rate.RateCreator
 │                        ├─ RateCreator.start_rate
 │                        │    ├─ Account.objects.filter(verfied=True)[:N]
 │                        │    ├─ uc.Chrome (--user-data-dir from Account.use_data)
 │                        │    └─ RateCreator.rate
 │                        │         ├─ WebDriverWait + Reviews tab + Write a review
 │                        │         ├─ pyautogui.locateCenterOnScreen(textarea.PNG, postbtn.PNG)
 │                        │         └─ RateLog.objects.create
 │                        └─ (profile_create exists but is commented out in start_rate)
 └─ uploadProxy ────────► Proxy.objects.create(unique_ip=True, region="random")

(Unreferenced at runtime)
VPN.Services.VPNSwapper.Swapper  ← no imports anywhere in active code
Generator.Services.mechanizm.IamHuman ← imported only in a commented line (generator.py:23)
extensionsManager.ExtensionsManager ← imported by gologin_lib.py only
```

## 3. HTTP Client Services

### 3.1 `gologin/Services/gologin_lib.py::GoLogin_OBJ`

Constants:
- `API_URL = 'https://api.gologin.com'`
- `PROFILES_URL = 'https://gprofiles-new.gologin.com/'`
- `GET_TIMEZONE_URL = 'https://geo.myip.link'`

Key methods used by the app:
- `__init__(options)` — stores `access_token = options.get('token')`, optional `profile_id`.
- `headers()` — `Authorization: Bearer <token>`, `User-Agent: Selenium-API`.
- `create(options)` — `GET /browser/fingerprint?os=<os>` then merges provided options into a profile payload and `POST /browser`; returns generated `id`.
- `getProfile(profile_id=None)` — `GET /browser/:id`; raises on 404 shape.
- Additional library capabilities (unused by active flows): `downloadProfileZip`, `uploadEmptyProfile`, `extractProfileZip`, `updatePreferences`, `startRemote`, `stopRemote`, `clearCookies`, `delete`, `profiles`, `getRandomPort`, and extension zip helpers.

> Duplicate: `BOT/gologin_lib.py` is byte-identical (SHA-256 `ea2cbd12…`). `BOT/tasks.py` imports the root copy.

### 3.2 `gologin/Services/goLogin.py::goLogin`

- `__init__` — reads `goLogin.objects.all().first().token`; instantiates `proxy()`.
- `get_randrom_unique_useragent()` — reads `./Generator/Data/useragent.txt` lines, retries until not in `useragent_used` (list is never appended to, so collisions are only checked against an always-empty list).
- `getProfile(proxy_require, region)` — `proxy.get_random_unique_proxy(region)` → `profile_create(proxy, user_agent, proxy_require)`.
- `profile_create(proxy, user_agent, proxy_require)` — builds GoLogin payload with `os: 'win'`, `browserType: 'chrome'`, optional HTTP proxy (`mode: 'http'`), returns `{'id', 'userAgent', 'proxy'}`. Prints `self.token` at line 39.

### 3.3 `Proxy/Services/proxy.py::proxy`

- `get_random_unique_proxy(region)` — filters proxies by region, skips any row referenced by an `Account` or with `used=True`; returns first candidate (or `None`).
- `get_random_proxy()` — selects from `objects.checkVerfied()`; falls back to excluding used IPs; contains a busy-wait `while proxies.objects.count() <= len(self.proxy_used): pass` at lines 24-25.
- `done_use_proxy(proxy)` — sets `used=True` and saves.

`ProxyManager.checkVerfied()` (`Proxy/models.py:7-10`) returns `(Q(verfied=True) | Q(unique_ip=True)) & Q(used=False)`.

### 3.4 `sms_activate/Services/SMSPVA.py::SMS`

State: `token_sms`, `allowed_number`, `access_ids` (list), and class-level country list (8 entries: Russia 0, Chile 151, Philippines 4, Indonesia 6, England 16, Thailand 52, India 22, Malaysia 7). Note `__init__` sets instance `token_sms`/`allowed_number` but `access_ids` is class-shared.

| Method | External call | Behavior |
| --- | --- | --- |
| `get_number(proxy_used)` | `GET https://sms-activate.org/stubs/handler_api.php?api_key=…&action=getNumber&service=go&country=<code>&verification=false` | Returns `"OUT OF NUMBER"` when `allowed_number == 0`; `"NO FUNDS"` on `NO_BALANCE`; otherwise parses `ACCESS_NUMBER:<id>:<phone>`, records `Number(phoneNumber, access_id, country)`, returns `"<phone>:<id>"` |
| `cancelActivation(phone, access_id)` | `GET https://api.sms-activate.org/stubs/handler_api.php?...action=setStatus&status=8&id=<id>` | Returns raw response text |
| `cancelAll()` | repeated `setStatus&status=8` per `access_ids` | Sleeps 125s on `EARLY_CANCEL_DENIED`; increments only on `ACCESS_CANCEL` |
| `getOTP(phone, access_id)` | `GET ...?action=getStatus&id=<id>` | Loops until `STATUS_OK`; returns `"WAIT"` otherwise; resets `allowed_number` to 0 on success (line 68 bug) |
| `doneActivate(phone, access_id)` | `GET ...?action=setStatus&status=6&id=<id>` | Confirms completion |

### 3.5 `VPN/Services/VPNSwapper.py::Swapper`

- `__init__` — captures `pub_ip = get_public_ip()` from `https://api.ipify.org`.
- `VPN(random_vpn)` — selects from hardcoded `vpns` list (X-VPN enabled; Proton/TunnelBear commented), opens app via Win-key shortcuts, clicks connect/disconnect images found under `./Account/VPNs/…` (stale path; actual assets are in `BOT/VPN/Services/VPNs/`), loops until `get_public_ip()` changes, returns `"SWAPPED"`.
- Not imported anywhere; `generator.py` VPN branch is commented out (`lines 60-62`).

### 3.6 `extensionsManager/extensionsManager.py::ExtensionsManager`

- `downloadExt(ids)` — builds Chrome Web Store CRX URL, reads `Location` via `requests.head`, derives version, downloads `.crx`, converts to zip via `crxToZip` (CRX2/CRX3 header parsing), extracts to `~/.gologin/extensions/chrome-extensions/<id>@<version>`, returns version.
- `extensionIsAlreadyExisted(settings, profileExtensionsCheck)` — compares extension ids from profile settings.
- Helpers: `crxToZip`, `calcLength`, `getExtMetadata`, `getExtVersion`.
- Imported by `gologin_lib.py` (`from extensionsManager import ExtensionsManager`), not used by active `create`/`getProfile` paths.

## 4. Browser Automation Services

### 4.1 `Generator/Services/generator.py::generator`

Class attributes: `token_sms` (hardcoded — see audit), `allowed_number`, `random_proxy`, `useragent_used`, `sms`, `WIDTH/HEIGHT = pyautogui.size()`.

#### `__init__(allowed_number, proxy_require, vpn_require, delay_value)`
Sets flags, creates `SMS(token_sms, allowed_number)`, `goLogin()`, `proxy()`.

#### `generate(number_accounts)`
Loop `range(number_accounts)`:
1. `gologin.getProfile(proxy_require, "random")` → `profile_data = {id, userAgent, proxy}`.
2. `chrome_user_data_directory = <cwd>\Generator\Data\accounts_data\<email>` created with `os.makedirs`.
3. `uc.Chrome(driver_executable_path=<cwd>\chromedriver1.exe, options=chrome_options, version_main=122)` with `--user-data-dir`, `--window-size=1024,800`, `--proxy-server=http://IP:Port`, `--no-sandbox`.
4. `driver.get("https://google.com/")`; if proxy has credentials, PyAutoGUI types username/password into the browser proxy dialog.
5. Loops `enter_data(...)` while state contains `"working"`.
6. `if 'state' == "Done":` (line 113, literal string bug) would call `proxy.done_use_proxy`. Otherwise prints state and enters `while driver: pass` spin.
7. `time.sleep(self.delay_value)` between accounts.

#### `enter_data(driver, proxy_used, user_agent, email, id)` — stage machine
State determined by `driver.current_url` substrings:
- Greeting/cookies: clicks `#L2AGLb` when present; clicks `.gb_Ba.gb_md.gb_Od.gb_me`.
- Language selection: loops for `en-US` option while URL contains `signin`, attempts "Create account" buttons.
- `name`: fills `#firstName`, `#lastName` (random from `names.txt`), `clickNext`.
- `birthdaygender`: selects `#gender` (Female/Male), `#month` (12 months), types `#day` (1–25), `#year` (2000–2005), `clickNext`.
- `username`: tries `[name="Username"]`; on missing/interactable elements selects a suggested email via `.BudEQ.rBUW7e` / `.sfqPrd.rBUW7e`; refreshes after 5 failed timer ticks; `clickNext`.
- **Creates `Account`** with `userName=fname`, `password=passw` (random 8–12 chars), `email=<email>@gmail.com`, `cookies=driver.get_cookies()`, `proxy=proxy_used`, `useragent=user_agent`.
- `password`: fills two `.whsOnd.zHQkBf` inputs with same password, `clickNext`.
- `phone`: if `allowed_number == 0` returns `"OUT OF Number"`; `sms.get_number`; fills `#phoneNumberId` with `+<phone>`; on `.Ekjuhf.Jj6Lae` / `.o6cuMc.Jj6Lae` (rejected number) sleeps then loops; `"NO FUNDS"` calls `cancelAll()`.
- OTP loop: `sleep(125)` → `sms.getOTP(phone, id)` → if not `"WAIT"` calls `doneActivate(phone, id)`; else clicks back button and reacquires a number (calling `cancelActivation` first). Then types OTP into `#code` and `clickNext`.
- Error checks via `checkError(url)` after stages; `"Error"` aborts.
- `addrecoveryemail` / `confirmation` bursts click `[type=button]`; note `return "Done"` occurs inside the `addrecoveryemail` branch **before** the verification writes. If flow reaches the end: sets `acc.verfied=True`, `acc.use_data=id`, `acc.save()`; if `proxy_require`, sets `proxy_used.verfied=True`.
- Returns `"Done"`.

Helpers:
- `checkError(url)` — returns `"Error"` on `"Error"`/`"error"` in URL or when `Generator/media/Error.PNG` is visible (confidence .8); otherwise `"good"`.
- `checkLoaded(driver)` — `WebDriverWait(driver, 15)` for `body`.
- `clickNext(driver)` — tries two Next button selectors, then `pyautogui.press("enter", presses=3)`.
- `activat()` — clicks screen center (`WIDTH/2, HEIGHT/2`).
- `enter_data_in_field(element, data)` — types char-by-char with randomized delays.
- `clear_unverfied_accounts()` — deletes all `Account` rows with `verfied=False`.

#### `mechanizm.py::IamHuman`
Warm-up helper class with `starter()` random dispatcher, `youtube`, `gmail`, `google_map_search`, `google_search`, etc. References nonexistent `./Account/mechnizms/...` images and duplicates `elif rand == 5`. Not active.

### 4.2 `Rate/Services/rate.py::RateCreator`

- `__init__` — `self.token = gologin.models.goLogin.objects.all()[0].token`.
- `profile_create(account)` — creates a GoLogin profile with `os: 'mac'` and proxy from `account.proxy`; references `self.random_proxy.password` (typo; model field is `paasword`). Commented out in `start_rate`.
- `start_rate(link, number_rates, number_stars, contentRates, delay_value)`:
  - `accounts = Account.objects.filter(verfied=True)[0:number_rates]`.
  - For `i in range(number_rates)`: reads `accounts[i].proxy`; builds Chrome `Options` with `--user-data-dir=<cwd>\Generator\Data\accounts_data\<Account.use_data>`, `--window-size=1024,800`, `--proxy-server=http://IP:Port`, `--no-sandbox`; launches `uc.Chrome(...version_main=122)`; waits via PyAutoGUI; `driver.get("https://www.google.com")`; types `proxy.userName`, Tab, `proxy.paasword`, Enter; then `driver.get(link)`.
  - Calls `rate(driver, number_stars, rates[0], accounts[i], number_rates, i)`; sleeps `delay_value`.
  - Note: every account receives `contentRates[0]`; `Number_traffic_sent` is recorded as loop index `i` (0-based).
- `rate(driver, number_stars, content_rate, account, number_all_rates, number_rate_id)`:
  - `WebDriverWait` 20s for body; clicks `[role="tab"]` whose `aria-label` contains `Reviews`; clicks `[aria-label="Write a review"]`; presses Tab/Enter sequence for stars; image-matches `./Rate/Services/textarea.PNG` and `postbtn.PNG` with confidence `.7`; types `content_rate`; writes `RateLog(Link=driver.current_url, Number_traffic_all, number_stars, account, content, Number_traffic_sent)`.
  - Swallows exceptions around image matching, then always returns `"Done"`.
- `enter_data_in_field` — char-by-char helper (unused in active path).

## 5. Reliability Observations (documented, not modified)

- Synchronous request threads block for full batches (minutes/hours due to `sleep(125)` OTP polling and `delay_value`).
- Broad `except`/`pass` blocks hide selector and network errors.
- `while driver: pass` and proxy busy-wait loops can consume CPU indefinitely.
- Screen-coordinate automation requires foreground focus; parallel runs collide.
- External API failures are not retried with backoff except SMS cancel (`125s`).
