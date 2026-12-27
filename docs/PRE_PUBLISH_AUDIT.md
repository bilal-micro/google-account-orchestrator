# Pre-Publish Audit — google-account-orchestrator

> Read-only audit of `main` @ `e7bcd89`. **No application code was modified.**
> All credential values below are **redacted**; only file paths and line numbers are given so you can rotate or remove them yourself.

## Severity Summary

| Severity | Count | Theme |
| --- | --- | --- |
| CRITICAL | 6 | Live credentials/tokens, populated database, insecure Django defaults |
| HIGH | 5 | Unauthenticated write endpoints, secret logging, plaintext storage |
| MEDIUM | 6 | Third-party names, committed binaries, duplicate module, OS-specific paths |
| LOW | 4 | Missing dependency manifest, license, git hygiene, informal commits |

---

## CRITICAL — Secrets & Live Operational Data

1. **Hardcoded GoLogin JWT (`BOT/tasks.py:27`)**
   - The scratch script embeds a `dev` JWT bearer token directly in source. **Rotate the GoLogin token** and remove the file or move to env.
2. **Hardcoded SOCKS5 proxy credentials (`BOT/tasks.py:47-53`)**
   - `host`, `port`, `username`, `password` are literal values in the profile payload. Rotate the proxy account.
3. **Hardcoded SMS-Activate API key (`BOT/Generator/Services/generator.py:25`)**
   - `token_sms` class attribute contains a live-looking API key used by `SMS(...)`. Rotate it and read from environment.
4. **Loose credential/URL scratch file (`test.txt:1,4-5`)**
   - Line 1: a live Google signup URL containing session tokens (`dsh`, `TL`).
   - Line 4: a raw public IP address.
   - Line 5: an 18-character credential/secret string.
   - **Delete `test.txt`** and rotate anything it references.
5. **Committed populated SQLite database (`BOT/db.sqlite3`, 208,896 bytes)**
   - Row counts verified read-only: `auth_user` 1, `django_session` 1, `django_admin_log` 66, `gologin_gologin` 1, `Proxy_proxy` 7, `Generator_account` 4, `Rate_ratelog` 3, `sms_activate_number` 23.
   - Even though `.gitignore` lists `db.sqlite3`, the file is **already tracked** (git tracks it regardless of ignore rules). It contains operational data, stored tokens, proxy credentials, phone numbers, and account records.
   - **Required remediation:** purge from all git history (`git filter-repo --path BOT/db.sqlite3 --invert-paths` or BFG), rotate every stored secret, then rotate admin/session credentials. Removing it in a new commit alone does not remove history exposure.
6. **Insecure Django defaults (`BOT/core/settings.py:23,26,28`)**
   - `SECRET_KEY` is a committed `django-insecure-...` value; `DEBUG = True`; `ALLOWED_HOSTS = []`. Replace with env-driven values for any non-local run.

## HIGH — Auth, Logging & Plaintext Storage

1. **Unauthenticated state-changing endpoints (`BOT/app/views.py:14,34,52`)**
   - `generteView.post`, `RateView.post`, and `uploadProxy` are `@csrf_exempt` and have no login/auth decorators. Anyone reaching the server can launch browser automation or upload proxies.
2. **Token printed to stdout (`BOT/gologin/Services/goLogin.py:39`)**
   - `print(self.token)` writes the GoLogin token to server logs.
3. **Sensitive request contents logged (`BOT/app/views.py:46-47,56`)**
   - `print(request.FILES)`, `print(request.POST)`, and `print(proxies)` dump uploaded proxy credentials and form payloads to stdout.
4. **SMS-Activate secrets/responses in URLs and logs (`BOT/sms_activate/Services/SMSPVA.py:29,31,45,53,63,65,73`)**
   - API key is placed in query strings (`api_key=...`) and raw responses are printed. Query strings can leak via proxies/logs; prefer POST bodies and redacted logging.
5. **Plaintext sensitive model fields**
   - `BOT/Generator/models.py:7,10` — `password`, `cookies` (note `cookies = driver.get_cookies()` stores a Python list in TextField; not encrypted).
   - `BOT/Proxy/models.py:16` — `paasword` (typo included) stored plaintext.
   - `BOT/gologin/models.py:6` — `token` stored plaintext in DB.

## MEDIUM — Third-Party Content, Binaries & Portability

1. **Third-party business name in source comment (`BOT/Rate/Services/rate.py:112`)**
   - Commented HTML snippet references a real clinic name embedded in an `aria-label`. Remove before public showcase if it identifies a real business/target.
2. **Committed Windows executables (~59 MB)**
   - `chromedriver.exe` (12,822,528 B), `BOT/chromedriver.exe` (12,275,200 B), `BOT/chromedriver1.exe` (16,909,824 B), `BOT/msedgedriver.exe` (17,221,584 B).
   - Bloat repository clones; should be downloaded per environment instead of versioned.
3. **Byte-for-byte duplicate module (SHA-256 identical)**
   - `BOT/gologin_lib.py` and `BOT/gologin/Services/gologin_lib.py` are both 26,643 bytes with identical hash (`ea2cbd12...`). Keep one canonical copy.
4. **Hardcoded Windows-oriented paths**
   - `BOT/Generator/Services/generator.py:78,86` (`\\Generator\\Data\\...`, `\\chromedriver1.exe`) and `BOT/Rate/Services/rate.py:77,86` use backslash paths and `version_main = 122`.
5. **Broken relative asset path (`BOT/VPN/Services/VPNSwapper.py:28,36`)**
   - Looks for `./Account/VPNs/<image>` but assets actually live under `BOT/VPN/Services/VPNs/` — this path only worked in an external/deployed layout.
6. **Scratch / WIP artifacts at repo root and BOT/**
   - `test.py` (unrelated SignalR sample), `test.txt`, `tests.txt`, `tasks.txt` (personal TODO notes), `BOT/tasks.py` (scratch GoLogin script with secrets), `BOT/Generator/Services/generator_new.py` (empty stub).

## LOW — Repository Hygiene

1. **No `requirements.txt` / `pyproject.toml`** — dependencies must be inferred from imports (`django>=5.0`, `django-jazzmin`, `selenium`, `undetected-chromedriver`, `pyautogui`, `opencv-python`, `requests`, `psutil`, `Pillow`).
2. **No `LICENSE` file** — add one before public distribution.
3. **Informal commit subjects** in history (e.g., `yaraab`, `hmmmmm`, `finish`, `.`).
4. **Mixed author identity** — commits authored under both `Belal Hassan` and `Bilal Hassan`.

---

## Known Codebase Bugs (documented read-only — NOT modified)

| Location | Issue |
| --- | --- |
| `BOT/Generator/Services/generator.py:113` | `if 'state' == "Done":` compares string literal instead of `state` variable; `done_use_proxy` and verification-spacing branch effectively unreachable. |
| `BOT/Rate/Services/rate.py:51` vs `BOT/Proxy/models.py:16` | Reads `.password` while the model field is spelled `paasword` → `AttributeError` in `profile_create` (commented out in `start_rate`). |
| `BOT/Generator/Services/mechanizm.py:22-25` | Duplicate `elif rand == 5:` makes `google_map_search()` unreachable. Module is imported but commented out in `generator.py:23`. |
| `BOT/sms_activate/Services/SMSPVA.py:68` | `self.allowed_number -= self.allowed_number` zeroes the counter instead of decrementing by 1. `getOTP` loops without timeout while `WAIT`; `cancelAll` can spin without incrementing on unexpected responses. |
| `BOT/Proxy/Services/proxy.py:24-25` | `while proxies.objects.count() <= len(self.proxy_used): pass` busy-wait loop can hang a request thread. |
| `BOT/app/views.py:28,50,65` | Return plain `HttpResponse("Done")` / `HttpResponse(200)` but templates (`generating.html:92`, `rating.html:95`, `add_proxy.html:31`) call `response.json()`, throwing a parse error after a successful response. |
| `BOT/app/admin.py:25-43,64-65` | `RateAdmin`, `RateLogAdmin`, `ContentAdmin` reference removed models/fields (`Rate`, `Content`, `category`); `RateLog` is registered without `RateLogAdmin` and `Category` unregistered custom admin. |
| `BOT/templates/base.html:41-56` | Script references `#scrollToTopBtn` which does not exist in any template → `null` dereference on scroll/click setup. |
| `BOT/app/views.py:27` + `generator.py:713-716` | `clear_unverfied_accounts()` deletes **all** unverified accounts after every batch, including rows from concurrent runs. |

---

## Recommended Pre-Publish Checklist

1. Rotate: GoLogin token, SMS-Activate key, proxy credentials, Google session/scratch secrets, admin/session credentials in `db.sqlite3`.
2. Delete or untrack: `test.txt`, `test.py`, `tasks.txt`, `tests.txt`, `BOT/tasks.py`, `BOT/db.sqlite3`, Windows driver binaries.
3. Purge history: `git filter-repo` (or BFG) for `BOT/db.sqlite3`, `test.txt`, `BOT/tasks.py`, and any secrets.
4. Externalize secrets into env vars using `.env.example`; rotate after rewrite.
5. Add `requirements.txt`, `LICENSE`, and a clear Responsible Use / Archived Prototype notice.
6. Add authentication + restore CSRF protection on write endpoints before any network exposure.
7. Deduplicate `gologin_lib.py` and fix Windows-only paths if portability is desired.
8. Keep the repository framed as an **archived educational / browser-automation architecture study**.
