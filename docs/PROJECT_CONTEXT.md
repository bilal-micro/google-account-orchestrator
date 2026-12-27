# Project Context Pack — google-account-orchestrator

> **Status:** Archived educational architecture study (2024). Read-only documentation of `main` @ `e7bcd89`.
> **Safety:** All credentials are redacted in this pack. See [`PRE_PUBLISH_AUDIT.md`](PRE_PUBLISH_AUDIT.md) for rotation and history-purge steps. Use only for learning about browser automation architecture.

## 1. Executive Overview

`google-account-orchestrator` is a Django 5.0 web application that acts as a local control plane for two desktop browser-automation workflows:

1. **Account generation** — creates isolated Chrome profiles, assigns fingerprints and proxies, walks through a multi-page signup form, acquires an OTP from SMS-Activate, and marks the account verified.
2. **Review submission** — reopens stored browser profiles, authenticates through the assigned HTTP proxy, navigates to a Google Maps URL, and posts ratings/reviews using Selenium plus PyAutoGUI screen matching.

The operator interacts through three Bootstrap pages (Generate, Rate, Add Proxy) or the Django/Jazzmin admin. No API consumers, public auth layer, or background workers exist.

## 2. Tech Stack & Runtime Topology

| Layer | Technology | Evidence |
| --- | --- | --- |
| Web framework | Django 5.0 | `BOT/core/settings.py`, `BOT/manage.py` |
| Admin UI | Jazzmin + Django admin | `INSTALLED_APPS[0] = 'jazzmin'`, `BOT/app/admin.py` |
| Database | SQLite (`BOT/db.sqlite3`) | `DATABASES['default']` |
| Browser automation | Selenium + `undetected-chromedriver` | `generator.py`, `rate.py` |
| Desktop automation | `pyautogui` + OpenCV confidence matching | `generator.py`, `rate.py`, `VPNSwapper.py` |
| Anti-detect API | GoLogin (`https://api.gologin.com`) | `gologin/Services/gologin_lib.py` |
| SMS OTP | SMS-Activate (`sms-activate.org`) | `sms_activate/Services/SMSPVA.py` |
| IP check | `https://api.ipify.org` | `VPN/Services/VPNSwapper.py` |
| Frontend | Django templates + Bootstrap 5.3 CDN + vanilla fetch | `BOT/templates/*.html` |
| Runtime target | Windows desktop (drivers, backslash paths, desktop focus) | `chromedriver1.exe`, generator/rate paths |

**Process model:** Single Django dev server process. Each POST request runs a synchronous Python loop that drives one visible Chrome window at a time. No Celery, Redis, Docker, or async infrastructure.

## 3. Repository & Module Map

| Path | Responsibility | Key symbols |
| --- | --- | --- |
| `BOT/core/settings.py` | Django config, INSTALLED_APPS, SQLite, templates dir | `SECRET_KEY`, `DEBUG`, `INSTALLED_APPS` |
| `BOT/core/urls.py` | Root URLconf: `/admin/` + includes `app.urls` | `urlpatterns` |
| `BOT/app/views.py` | Three HTTP handlers; instantiates `generator` / `RateCreator` | `generteView`, `RateView`, `uploadProxy` |
| `BOT/app/urls.py` | Routes `/generate`, `/generate_start`, `/rate`, `/rate_start`, `/proxy` | `app_name = 'app'` |
| `BOT/app/admin.py` | Model admin registrations (some stale) | `AccountAdmin`, `ProxyAdmin`, `NumberAdmin`, `VPNAdmin` |
| `BOT/Generator/Services/generator.py` | Signup state machine and account lifecycle | `generator.generate`, `enter_data`, `checkError`, `checkLoaded`, `clear_unverfied_accounts` |
| `BOT/Generator/Services/mechanizm.py` | Unused warm-up/scrolling helpers | `IamHuman.starter` (imported only in a comment) |
| `BOT/Generator/Services/generator_new.py` | Empty placeholder | `GeneratorGUI` |
| `BOT/Proxy/Services/proxy.py` | Proxy selection and usage marking | `proxy.get_random_unique_proxy`, `get_random_proxy`, `done_use_proxy` |
| `BOT/Rate/Services/rate.py` | Review batch orchestration and PyAutoGUI submission | `RateCreator.start_rate`, `rate`, `profile_create` |
| `BOT/gologin/Services/goLogin.py` | Builds GoLogin profile from DB token/UA/proxy | `goLogin.getProfile`, `profile_create` |
| `BOT/gologin/Services/gologin_lib.py` | GoLogin HTTP client (profiles, browser launch helpers, CRX) | `GoLogin_OBJ`, `getRandomPort` |
| `BOT/sms_activate/Services/SMSPVA.py` | SMS-Activate purchase/poll/cancel API client | `SMS.get_number`, `getOTP`, `doneActivate`, `cancelActivation`, `cancelAll` |
| `BOT/VPN/Services/VPNSwapper.py` | Desktop VPN toggle + IP change verification | `Swapper.VPN`, `get_public_ip` |
| `BOT/extensionsManager/extensionsManager.py` | Chrome extension CRX download & unpack | `ExtensionsManager.downloadExt`, `crxToZip` |
| `BOT/tasks.py` | Standalone scratch GoLogin script (contains secrets) | module-level GoLogin profile creation |
| `BOT/templates/*.html` | Operator UI with `fetch` POST handlers | `generating.html`, `rating.html`, `add_proxy.html`, `base.html` |
| `showcase/`, `docs/` | Portfolio presentation & documentation (non-runtime) | `demo.html`, `FlowSimulator.tsx` |

Deep dives: [`context/01_architecture_and_services.md`](context/01_architecture_and_services.md) · [`context/02_data_and_routes.md`](context/02_data_and_routes.md)

## 4. Data Models & State Persistence

Database: SQLite at `BOT/db.sqlite3`. Committed row counts (read-only check): `Generator_account` 4, `Generator_category` 1, `Proxy_proxy` 7, `Rate_ratelog` 3, `gologin_gologin` 1, `sms_activate_number` 23, `VPN_vpn` 0, `auth_user` 1, `django_admin_log` 66.

| Model | App | Fields | Notes |
| --- | --- | --- | --- |
| `Category` | Generator | `name` | Grouping label for accounts |
| `Account` | Generator | `userName`, `password`, `email`, `proxy` (FK Proxy, nullable), `cookies`, `useragent`, `verfied` (default False), `category` (FK Category, nullable), `use_data` (nullable) | `password`/`cookies` plaintext; `use_data` stores Chrome profile folder id; `verfied` gates review eligibility |
| `Proxy` | Proxy | `IP`, `Port`, `userName`, `paasword`, `verfied`, `unique_ip`, `used`, `region` | Custom manager `ProxyManager.checkVerfied()` → `(verfied=True OR unique_ip=True) AND used=False` |
| `RateLog` | Rate | `Link`, `Number_traffic_all`, `Number_traffic_sent`, `number_stars`, `account` (FK Account), `content`, `time` (auto) | One row per submitted review attempt |
| `goLogin` | gologin | `token` | First row's token used by `goLogin` and `RateCreator` |
| `Number` | sms_activate | `phoneNumber`, `country`, `access_id` | History of acquired numbers |
| `VPN` | VPN | `vpn_name`, `connect_btn`, `disconnect_btn`, `id_window` | Data model exists; runtime uses hardcoded `Swapper.vpns` list instead |

**File-system state:** Chrome profile folders under `BOT/Generator/Data/accounts_data/<email>` (gitignored via `accounts_data`); static assets in `BOT/Generator/Data/{names.txt,useragent.txt}`, `BOT/Generator/media/`, `BOT/Rate/Services/*.PNG`, `BOT/VPN/Services/VPNs/`.

## 5. API / HTTP Contracts

All mutating routes are `@csrf_exempt` with no authentication. See [`context/02_data_and_routes.md`](context/02_data_and_routes.md) for request/response shape details.

| Method | Path | Input | Output (actual) | Downstream |
| --- | --- | --- | --- | --- |
| GET | `/generate` | — | `generating.html` | — |
| POST | `/generate_start` | JSON `{number_allowed, account_number, use_proxy, use_vpn, ratio}` | `HttpResponse("Done")` (plain text) | `generator(...).generate(account_number)` → `clear_unverfied_accounts()` |
| GET | `/rate` | — | `rating.html` | — |
| POST | `/rate_start` | multipart `link`, `number_traffic`, `stars`, `timer`, `file` (newline reviews) | `HttpResponse(200)` (empty body) | `RateCreator().start_rate(...)` |
| GET | `/proxy` | — | `add_proxy.html` | — |
| POST | `/proxy` | multipart `file` lines `IP:Port:user:pass` | `HttpResponse(200)` | `Proxy.objects.create(..., unique_ip=True, region="random")` |
| — | `/admin/` | Django admin auth | Jazzmin admin | Model CRUD |

## 6. Core Execution Flows

### 6.1 Account generation (`POST /generate_start`)
1. `generteView.post` (`BOT/app/views.py:15`) parses JSON, computes `delay_value = 1440 / ratio`, constructs `generator(number_allowed, use_proxy, use_vpn, delay_value)`, calls `generate.generate(account_number)`, then `clear_unverfied_accounts()`.
2. `generator.__init__` creates `SMS(token_sms, allowed_number)`, `goLogin()`, `proxy()` — `BOT/Generator/Services/generator.py:34-41`.
3. For each account: `goLogin.getProfile` → `proxy.get_random_unique_proxy("random")` → `GoLogin_OBJ.create(...)` + `getProfile(id)` → return `{id, userAgent, proxy}`.
4. Chrome launches with `--user-data-dir`, `--proxy-server=http://IP:Port`, `driver_executable_path=...\chromedriver1.exe`, `version_main=122`.
5. `enter_data` walks Google signup: language/cookie handling → name → birthday/gender → username/email → creates `Account` row immediately → password → phone → OTP → recovery/confirmation checks → sets `verfied=True`, `use_data=id`, and proxy `verfied=True`.
6. On SMS failures: `NO FUNDS` → `cancelAll()`; OTP `WAIT` → `cancelActivation` + reacquire; `EARLY_CANCEL_DENIED` → 125s sleep retry.
7. After the loop, `clear_unverfied_accounts()` deletes all `Account` rows with `verfied=False`.

### 6.2 Review submission (`POST /rate_start`)
1. `RateView.post` (`BOT/app/views.py:35`) reads multipart fields, uploads `file` decoded and split by `\r\n`, logs files/POST, constructs `RateCreator()` (loads first `goLogin.token`), calls `start_rate(...)`.
2. `start_rate` selects `Account.objects.filter(verfied=True)[:number_rates]`. For each account it builds `Options()` with the saved `--user-data-dir` from `Account.use_data`, proxy server from `Account.proxy`, and launches `uc.Chrome(...)`.
3. It types proxy credentials via PyAutoGUI after `driver.get("https://www.google.com")`, navigates to the target `link`, then calls `rate(...)`.
4. `rate` waits for body, clicks the `Reviews` tab, clicks `Write a review`, tabs/presses enter for stars, locates `textarea.PNG` and `postbtn.PNG` via `pyautogui.locateCenterOnScreen(..., confidence=.7)`, types the review, and creates a `RateLog`.
5. Pacing: `time.sleep(delay_value)` after each account.

### 6.3 Proxy ingestion (`POST /proxy`)
1. `uploadProxy` decodes upload, splits lines by `\r\n`, splits each by `:`, and creates `Proxy(IP, Port, userName, paasword, unique_ip=True, region="random")`.
2. GET renders `add_proxy.html`.

### 6.4 GoLogin profile creation
- `goLogin.profile_create` (`BOT/gologin/Services/goLogin.py:26-65`) constructs `GoLogin_OBJ({"token": ...})`, calls `.create({...})` which fetches a random fingerprint (`GET /browser/fingerprint?os=...`) then `POST /browser`, and `.getProfile(profile_id)` (`GET /browser/:id`).

## 7. Configuration, Testing & Extension Guide

- **Runtime command:** `cd BOT && python manage.py runserver` (settings module `core.settings`).
- **Settings:** `SECRET_KEY`, `DEBUG=True`, `ALLOWED_HOSTS=[]`, SQLite `BASE_DIR/db.sqlite3`, templates dir `BOT/templates`.
- **Env vars:** only `DJANGO_SETTINGS_MODULE=core.settings` is read (`BOT/manage.py:9`, `wsgi.py:14`, `asgi.py:14`). Recommended externalization is documented in `.env.example`.
- **Tests:** none in repository (no `tests.py` or pytest config). Verification of documentation artifacts only.
- **Safe extension points (if this were to be modernized):**
  - Replace hardcoded tokens (`generator.py:25`, `tasks.py:27,47-53`) with environment/config loading.
  - Introduce a task queue around `generator.generate` / `RateCreator.start_rate` to avoid blocking HTTP requests.
  - Add auth + CSRF protection on `app/views.py` and return JSON responses matching template `response.json()` expectations.
  - Deduplicate `BOT/gologin_lib.py` and `BOT/gologin/Services/gologin_lib.py`.
  - Replace PyAutoGUI screen coordinates with explicit waits/selectors where possible to avoid desktop-focus coupling.

## 8. Known Issues & Documentation Notes

Historical bugs are catalogued in [`PRE_PUBLISH_AUDIT.md`](PRE_PUBLISH_AUDIT.md) (including `generator.py:113` literal comparison, `rate.py:51` vs `Proxy.paasword`, duplicate `elif rand == 5`, `SMSPVA.py:68` counter reset, `views.py:28,50,65` response mismatch, stale admin classes). This pack documents them read-only and does not modify source.
