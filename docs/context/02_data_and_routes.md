# 02 — Data Models, Migrations & Routes

> Read-only reference for `google-account-orchestrator` @ `e7bcd89`. Verified directly from models, migrations, views, urls, templates, and read-only SQLite row counts.

## 1. Entity-Relationship Overview

```
Category (Generator)  1 ──── *  Account (Generator)
                                   ▲            ▲
Proxy (Proxy)  1 ──── *  Account   │            │ * 
                                   │            │
                                   │            └────────  RateLog (Rate)
                                   │ *                       (FK account)
                              Account
goLogin (gologin)  — standalone token row (first row used)
Number (sms_activate) — standalone history of phone numbers
VPN (VPN) — standalone UI image/id config (unused at runtime)
```

Relationship details from models:
- `Account.proxy` → `Proxy` (FK, `on_delete=CASCADE`, `null=True`).
- `Account.category` → `Category` (FK, `CASCADE`, `null=True`).
- `RateLog.account` → `Account` (FK, `CASCADE`, not nullable).

## 2. Models & Schema

### 2.1 `Generator.models`
| Model | Field | Type / Options |
| --- | --- | --- |
| `Account` | `userName` | `CharField(max_length=100)` |
| | `password` | `CharField(max_length=100)` |
| | `email` | `CharField(max_length=100)` |
| | `proxy` | `ForeignKey(Proxy, CASCADE, null=True)` |
| | `cookies` | `TextField` |
| | `useragent` | `TextField` |
| | `verfied` | `BooleanField(default=False)` |
| | `category` | `ForeignKey("Category", CASCADE, null=True)` |
| | `use_data` | `CharField(max_length=100, null=True)` |
| `Category` | `name` | `CharField(max_length=100)`; `__str__` returns name |

Migrations: `0001_initial.py`, `0002_account_use_data.py`.

### 2.2 `Proxy.models`
| Model | Field | Type / Options |
| --- | --- | --- |
| `Proxy` | `IP` | `CharField(max_length=100)` |
| | `Port` | `CharField(max_length=100)` |
| | `userName` | `CharField(max_length=100, null=True)` |
| | `paasword` | `CharField(max_length=100, null=True)` *(typo is the actual column name)* |
| | `verfied` | `BooleanField(default=False)` |
| | `unique_ip` | `BooleanField(default=False)` |
| | `used` | `BooleanField(default=False)` |
| | `region` | `CharField(max_length=100, null=True)` |

Custom manager:
```python
class ProxyManager(Manager):
    def checkVerfied(self):
        return super().get_queryset().filter(
            (Q(verfied=True) | Q(unique_ip=True)) & Q(used=False)
        )
```
`objects = ProxyManager()`; `__str__` returns `IP`.

Migrations: `0001_initial.py`, `0002_proxy_paasword_proxy_username.py`, `0003_proxy_verfied.py`, `0004_proxy_region_proxy_unique_ip_proxy_used.py`, `0005_alter_proxy_region.py`.

### 2.3 `Rate.models`
| Model | Field | Type / Options |
| --- | --- | --- |
| `RateLog` | `Link` | `URLField` |
| | `Number_traffic_all` | `IntegerField` |
| | `Number_traffic_sent` | `IntegerField(default=0)` |
| | `number_stars` | `IntegerField(default=4)` |
| | `account` | `ForeignKey(Account, CASCADE)` |
| | `content` | `TextField` |
| | `time` | `TimeField(auto_now_add=True)` |

Migrations: `0001_initial.py` (initial Rate/Content/Category), `0002_remove_rate_category_remove_content_category_and_more.py` (removes Rate & Content, then `RateLog`/Category adjustments).

### 2.4 `gologin.models`
| Model | Field | Type |
| --- | --- | --- |
| `goLogin` | `token` | `TextField` |

Migrations: `0001_initial.py`, `0002_alter_gologin_token.py`, `0003_alter_gologin_token.py`.

### 2.5 `sms_activate.models`
| Model | Field | Type |
| --- | --- | --- |
| `Number` | `phoneNumber` | `CharField(max_length=100)` |
| | `country` | `CharField(max_length=100)` |
| | `access_id` | `CharField(max_length=100)` |

Migration: `0001_initial.py`.

### 2.6 `VPN.models`
| Model | Field | Type |
| --- | --- | --- |
| `VPN` | `vpn_name` | `CharField(max_length=100)` |
| | `connect_btn` | `ImageField(null=True)` |
| | `disconnect_btn` | `ImageField(null=True)` |
| | `id_window` | `IntegerField(default=0)` |

Migration: `0001_initial.py`. No `MEDIA_URL`/`MEDIA_ROOT` configured in `settings.py`.

## 3. Committed Database Snapshot

Verified read-only counts in `BOT/db.sqlite3` (208,896 bytes):

| Table | Rows |
| --- | --- |
| `Generator_account` | 4 |
| `Generator_category` | 1 |
| `Proxy_proxy` | 7 |
| `Rate_ratelog` | 3 |
| `gologin_gologin` | 1 |
| `sms_activate_number` | 23 |
| `VPN_vpn` | 0 |
| `auth_user` | 1 |
| `django_admin_log` | 66 |
| `django_session` | 1 |
| `django_migrations` | 32 |

**This file must be purged from git history and its credentials rotated** — see `docs/PRE_PUBLISH_AUDIT.md`.

## 4. Admin Registrations (`BOT/app/admin.py`)

Registered:
- `Account` with `AccountAdmin` — list: `userName`, `password`, `email`, `proxy`, `useragent`, `verfied`.
- `goLogin` (default admin).
- `Proxy` with `ProxyAdmin` — list: `IP`, `Port`, `userName`, `paasword`, `verfied`, `unique_ip`, `used`, `region`.
- `RateLog` (default admin — `RateLogAdmin` class exists but is not used).
- `Category` (default).
- `Number` with `NumberAdmin` — list: `phoneNumber`, `country`, `access_id`.
- `VPN` with `VPNAdmin` — list: `vpn_name`, `connect_btn`, `disconnect_btn`, `id_window`.

Stale/unused admin classes: `RateAdmin` (fields `Link`, `Number_traffic`, `number_stars`, `category` — model/fields no longer exist), `RateLogAdmin` (`rate`, `content`), `ContentAdmin` (`content`, `category`). Referencing them at import is safe because `list_display` is validated lazily/at use, but they are inconsistent.

## 5. URL Map

`BOT/core/urls.py`:
```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.urls', namespace='app')),
]
```

`BOT/app/urls.py` (`app_name = 'app'`):

| URL name | Pattern | View | Methods |
| --- | --- | --- | --- |
| `app:generateGet` | `/generate` | `generteView.get` | GET |
| `app:generatePost` | `/generate_start` | `generteView.post` | POST |
| `app:rateGet` | `/rate` | `RateView.get` | GET |
| `app:ratePost` | `/rate_start` | `RateView.post` | POST |
| `app:uploadProxy` | `/proxy` | `uploadProxy` | GET, POST |

## 6. HTTP Contracts & Request/Response Shapes

### 6.1 `GET /generate` → `generating.html`
- Template extends `base.html`, loads Bootstrap 5.3 from CDN.
- Inputs: `numberField` (number_allowed), `numberAccount` (account_number), `numberAccountPerDay` (ratio), `useProxy`, `useVPN`.
- `startFunction()` POSTs JSON with `Content-Type: application/json` to `{% url "app:generatePost" %}`:
  ```json
  {
    "number_allowed": "<string|number>",
    "account_number": "<string|number>",
    "use_proxy": "<bool>",
    "use_vpn": "<bool>",
    "ratio": "<string|number>"
  }
  ```
- Handler: `generteView.post` reads `json.loads(request.body)`, computes `delay_value = 1440 / int(ratio)`, calls `generator(int(number_allowed), use_proxy, use_vpn, delay_value).generate(int(account_number))`, then `clear_unverfied_accounts()`, returns `HttpResponse("Done")`.
- **Mismatch:** template checks `response.ok` then calls `response.json()`; server body `"Done"` is not valid JSON → JS parse rejection after success.

### 6.2 `POST /generate_start`
- CSRF exempt (`@csrf_exempt`). No auth. Blocks until all accounts finish.
- Missing-key behavior: `data['number_allowed']`, etc. raise `KeyError` → 500 if absent.

### 6.3 `GET /rate` → `rating.html`
- Inputs: `link` (text), `traffic` (number_traffic), `stars`, `timer` (ratio of rating/day), `file` (newline-delimited review texts).
- `start()` builds `FormData` with `file`, `link`, `number_traffic`, `stars`, `timer` and POSTs to `{% url "app:ratePost" %}`.
- **Mismatch:** template calls `response.json()` after `alert("done")`; server returns `HttpResponse(200)` with empty body → JSON parse error.

### 6.4 `POST /rate_start`
- CSRF exempt, no auth.
- Reads `request.POST` keys `link`, `number_traffic`, `stars`, `timer`; reads `request.FILES['file']`, decodes and splits by `\r\n`.
- Prints `request.FILES`, `request.POST` (leaks proxy/upload metadata to stdout).
- Computes `delay_value = 1440 / int(timer)`, calls `RateCreator().start_rate(link=..., number_rates=int(number_traffic), number_stars=int(stars), contentRates=contents, delay_value=delay_value)`, returns `HttpResponse(200)`.

### 6.5 `GET /proxy` → `add_proxy.html`
- Single file input; POSTs `FormData(file)` to `{% url "app:uploadProxy" %}`.
- **Mismatch:** `response.json()` on empty `HttpResponse(200)`.

### 6.6 `POST /proxy`
- CSRF exempt, no auth.
- Reads `request.FILES['file']`, prints raw content, decodes and splits `\r\n`.
- Each line parsed as `IP:Port:user:pass` (will raise `IndexError` on blank/malformed lines, e.g. trailing newline).
- Creates `Proxy(IP, Port, userName, paasword, unique_ip=True, region="random").save()`.
- Note: `Proxy` field is `paasword`; views correctly use that typo.

## 7. Templates & UI Contracts

| Template | Extends | Routes referenced | Notes |
| --- | --- | --- | --- |
| `base.html` | — | `app:generateGet`, `app:rateGet`, `app:uploadProxy` | Bootstrap 5.3 CSS/JS via jsDelivr; `#scrollToTopBtn` JS references nonexistent element (lines 41-56) |
| `generating.html` | `base.html` | `app:generatePost` | Inline CSS; alerts "Dont Be number account up to 10…" when proxy unchecked; JSON fetch |
| `rating.html` | `base.html` | `app:ratePost` | Inline CSS; multipart fetch; expects JSON response |
| `add_proxy.html` | `base.html` | `app:uploadProxy` | Inline CSS; multipart fetch; expects JSON response |

## 8. Dynamic Data & External API Contracts

| Source | Endpoint / Path | Direction | Consumed by |
| --- | --- | --- | --- |
| GoLogin | `GET https://api.gologin.com/browser/fingerprint?os=<os>` | outbound | `GoLogin_OBJ.create` |
| GoLogin | `POST https://api.gologin.com/browser` | outbound | `GoLogin_OBJ.create` |
| GoLogin | `GET https://api.gologin.com/browser/:id` | outbound | `GoLogin_OBJ.getProfile` |
| GoLogin | `GET https://geo.myip.link` | outbound | `GoLogin_OBJ.getTimeZone` |
| SMS-Activate | `GET https://sms-activate.org/stubs/handler_api.php?...action=getNumber&service=go&country=<code>` | outbound | `SMS.get_number` |
| SMS-Activate | `GET https://api.sms-activate.org/stubs/handler_api.php?...action=getStatus/setStatus` | outbound | `SMS.getOTP`, `cancelActivation`, `cancelAll`, `doneActivate` |
| IP check | `GET https://api.ipify.org` | outbound | `Swapper.get_public_ip` |
| Names | `./Generator/Data/names.txt` (relative to `BOT/`) | file read | `generator.get_random_name` (indexes 0–999) |
| User agents | `./Generator/Data/useragent.txt` | file read | `goLogin.get_randrom_unique_useragent` |
| Templates (images) | `./Generator/media/Error.PNG`, `./Rate/Services/textarea.PNG`, `postbtn.PNG`, `./Account/VPNs/*` | file read | PyAutoGUI matching |
| Chrome profiles | `BOT/Generator/Data/accounts_data/<email>` | directory create/reuse | `generator.generate`, `RateCreator.start_rate` |

## 9. Known Data/Routing Bugs (read-only)

- Response shape mismatch between plain `HttpResponse` and template `response.json()` on all three POST endpoints.
- `RateCreator.profile_create` reads `.password` instead of `Proxy.paasword`.
- `generator.enter_data` creates `Account` before verification and returns `"Done"` inside the `addrecoveryemail` branch before setting `verfied=True` / `use_data` on some paths.
- `clear_unverfied_accounts()` deletes all unverified rows globally, not only rows created by the current run.
- `uploadProxy` split on `\r\n` leaves trailing empty line → `IndexError` on typical trailing-newline files.
- `Proxy_manager.get_random_proxy` busy-wait loop and `generator.generate` `while driver: pass` spin.
