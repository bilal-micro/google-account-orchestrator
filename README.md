# google-account-orchestrator

**A Django-controlled browser automation lab that orchestrates GoLogin fingerprint profiles, proxy/VPN rotation, SMS OTP verification, and Selenium + PyAutoGUI Google account and Maps review workflows.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Selenium](https://img.shields.io/badge/Selenium-WebDriver-43B02A?logo=selenium&logoColor=white)
![GoLogin](https://img.shields.io/badge/GoLogin-Anti--Detect-1E3A8A)
![PyAutoGUI](https://img.shields.io/badge/PyAutoGUI-Desktop%20Automation-7C3AED)
![Jazzmin](https://img.shields.io/badge/Admin-Jazzmin-2F9E44)

> **Archived Prototype — Educational Architecture Study**
> This repository is preserved as a study of a 2024 desktop browser-automation orchestrator. It is not maintained, has no automated tests, and relies on Windows-only tooling, desktop focus, and third-party anti-detect/SMS services.
>
> **Responsible Use Notice:** The architecture is presented for learning about session isolation, proxy rotation, OTP polling, and Django control planes. Do **not** use it to create inauthentic accounts, manipulate reviews, evade platform controls, or violate Google's Terms of Service or applicable law. See [`docs/PRE_PUBLISH_AUDIT.md`](docs/PRE_PUBLISH_AUDIT.md) for the required secret-rotation and history-purge checklist before publishing.

---

## The Problem & Architectural Approach

Automating multi-step browser signup and review workflows exposes five hard problems. This codebase attempts one answer for each, inside a single Django project:

| Challenge | Approach in this repository |
| --- | --- |
| Browser fingerprint diversity | GoLogin profile creation per run via `gologin/Services/gologin_lib.py` (`POST /browser`, `/browser/fingerprint`) |
| Session isolation between accounts | Per-account Chrome `--user-data-dir` folder under `Generator/Data/accounts_data/<email>` and `Account.use_data` for later replay |
| IP diversity | Uploaded proxy pool with `Proxy.unique_ip` / `verfied` / `used` flags, plus an optional desktop VPN switcher that detects public-IP change through `api.ipify.org` |
| Out-of-band verification | Stateful SMS-Activate client with status codes (`STATUS_OK`, `NO_BALANCE`, `EARLY_CANCEL_DENIED`, `ACCESS_CANCEL`) and cancel/retry lifecycle |
| Human-unfriendly widgets | Hybrid strategy: Selenium DOM actions first, `pyautogui.locateCenterOnScreen` image matching for OS proxy dialogs, VPN buttons, and review modals |

**Trade-off by design:** Django serves as a synchronous control plane. Views block for the full run (`generator.generate(...)`, `RateCreator.start_rate(...)`), with pacing implemented via `time.sleep(delay_value)` — there is no Celery, Redis, queue, or async worker in the repository.

---

## System Architecture

```mermaid
flowchart LR
    subgraph Clients["Operator & Admin"]
        UI["templates/*.html<br/>generating · rating · add_proxy"]
        ADMIN["Django Admin + Jazzmin"]
    end

    subgraph Django["Django 5.0 Control Plane (BOT/)"]
        URLS["core/urls.py → app/urls.py"]
        VIEWS["app/views.py<br/>/generate_start · /rate_start · /proxy"]
        GEN["generator<br/>Generator/Services/generator.py"]
        RATE["RateCreator<br/>Rate/Services/rate.py"]
        PROXY["proxy<br/>Proxy/Services/proxy.py"]
        GL["goLogin + GoLogin_OBJ<br/>gologin/Services/*"]
        SMS["SMS<br/>sms_activate/Services/SMSPVA.py"]
        VPN["Swapper<br/>VPN/Services/VPNSwapper.py"]
        EXT["ExtensionsManager<br/>extensionsManager/"]
    end

    subgraph Runtime["Desktop & Browser Layer"]
        UC["undetected-chromedriver + Selenium"]
        PG["PyAutoGUI + OpenCV image matching"]
        PROFILES["Chrome profiles<br/>Generator/Data/accounts_data/*"]
    end

    subgraph Data["Persistence"]
        DB[("SQLite<br/>BOT/db.sqlite3")]
        DATA["Data assets<br/>names.txt · useragent.txt · PNG templates"]
    end

    subgraph External["External Services"]
        GOLOGIN["api.gologin.com"]
        SMSAPI["sms-activate.org"]
        IPIFY["api.ipify.org"]
        GOOGLE["Google Accounts & Maps"]
    end

    UI --> URLS --> VIEWS
    ADMIN --> DB
    VIEWS --> GEN
    VIEWS --> RATE
    VIEWS --> PROXY
    GEN --> PROXY
    GEN --> GL
    GEN --> SMS
    GEN --> UC
    GEN --> PG
    RATE --> UC
    RATE --> PG
    GEN -. optional .-> VPN
    GL --> GOLOGIN
    SMS --> SMSAPI
    VPN --> IPIFY
    UC --> GOOGLE
    UC --> PROFILES
    GEN --> DB
    RATE --> DB
    GL --> DB
    PROXY --> DB
    SMS --> DB
    GEN --> DATA
```

---

## Core Workflow — `/generate_start` Happy Path & Recovery

```mermaid
sequenceDiagram
    participant Op as Operator UI
    participant View as app.views.generteView.post
    participant Gen as generator.generate / enter_data
    participant GL as goLogin + GoLogin_OBJ
    participant Px as proxy.get_random_unique_proxy
    participant Chr as Chrome + PyAutoGUI
    participant Sms as SMS (SMSPVA)
    participant DB as SQLite
    participant Ext as SMS-Activate API

    Op->>View: POST /generate_start {number_allowed, account_number, use_proxy, use_vpn, ratio}
    View->>View: delay_value = 1440 / ratio
    View->>Gen: generate(account_number) → SMS(token_sms, number_allowed)
    loop each account
        Gen->>GL: getProfile(proxy_require, "random")
        GL->>Px: get_random_unique_proxy(region)
        Px-->>GL: Proxy(verfied|unique_ip, used=False)
        GL->>GL: POST api.gologin.com/browser + GET /browser/:id
        GL-->>Gen: {id, userAgent, proxy}
        Gen->>Chr: launch uc.Chrome(--user-data-dir, --proxy-server)
        Chr->>Chr: google.com → proxy dialog typed via PyAutoGUI
        Gen->>Chr: enter_data(): name → birthday/gender → username/password
        Gen->>DB: Account.objects.create(... cookies, proxy, useragent)
        Gen->>Sms: get_number(proxy_used)
        Sms->>Ext: getNumber(service=go, country=random)
        Ext-->>Sms: ACCESS_NUMBER:id:phone
        Sms->>DB: Number(phoneNumber, country, access_id)
        Gen->>Chr: type +phone → clickNext
        loop poll OTP every 125s
            Sms->>Ext: getStatus(id)
            alt STATUS_OK
                Ext-->>Sms: ACCESS_READY / code
                Sms->>Ext: setStatus(status=6)
                Gen->>Chr: submit code
            else WAIT
                Gen->>Sms: cancelActivation(status=8) → acquire new number
            else EARLY_CANCEL_DENIED
                Sms->>Sms: sleep(125) then retry cancelAll()
            else NO_BALANCE
                Sms->>Sms: cancelAll() and abort
            end
        end
        Gen->>DB: Account.verfied=True and use_data=id · Proxy.verfied=True
    end
    Gen->>DB: clear_unverfied_accounts() deletes verfied=False rows
    View-->>Op: HttpResponse("Done") — template expects JSON
```

**Error & edge paths visible in the code:**

- `NO_BALANCE` from SMS-Activate → `SMS.get_number` returns `"NO FUNDS"`, `generator` calls `sms.cancelAll()`.
- Rejected phone number (`.Ekjuhf.Lj6Lae` error) → loop acquires a new number.
- OTP `WAIT` poll → `cancelActivation(status=8)` and reacquire.
- `EARLY_CANCEL_DENIED` → 125-second backoff before retry in `cancelAll()`.
- `checkError()` detects `error` in URL or `Generator/media/Error.PNG` on screen → returns `"Error"` and aborts the account.
- After each batch, `clear_unverfied_accounts()` deletes all `Account` rows with `verfied=False`.

---

## Engineering Highlights

1. **Per-account browser state persistence** — Chrome launches with `--user-data-dir` keyed by generated email; `Account.use_data` stores the identity so the review pipeline can reopen the same profile later (`BOT/Generator/Services/generator.py:78-86`, `BOT/Rate/Services/rate.py:77-86`).
2. **Custom proxy allocation semantics** — `ProxyManager.checkVerfied()` filters `(verfied=True OR unique_ip=True) AND used=False`; `proxy.get_random_unique_proxy(region)` excludes proxies already attached to accounts or marked used (`BOT/Proxy/models.py:7-10`, `BOT/Proxy/Services/proxy.py:8-15`).
3. **Stateful SMS OTP client** — `SMS` tracks acquired `access_id`s, maps status responses, consumes `allowed_number`, and persists every phone number to `sms_activate.Number` (`BOT/sms_activate/Services/SMSPVA.py`).
4. **Six-app modular Django domain layout + Jazzmin admin** — `Generator`, `Proxy`, `Rate`, `gologin`, `sms_activate`, `VPN` plus the `app` view/template layer, registered in `BOT/core/settings.py` with `jazzmin` first.
5. **Hybrid DOM + computer-vision automation & CRX unpacking** — Selenium handles form fields; PyAutoGUI image templates (`textarea.PNG`, `postbtn.PNG`, VPN buttons) handle native/opaque surfaces; `ExtensionsManager` downloads CRX extensions, strips CRX headers (`crxToZip`), and extracts them under `~/.gologin/extensions/chrome-extensions` (`BOT/extensionsManager/extensionsManager.py`).

---

## Annotated Directory Structure

```text
google-account-orchestrator/
├── README.md                     # This document
├── .env.example                  # Env var template (active + recommended)
├── docs/
│   ├── PROJECT_CONTEXT.md        # Context pack index
│   ├── PRE_PUBLISH_AUDIT.md      # Security & hygiene audit
│   ├── context/
│   │   ├── 01_architecture_and_services.md
│   │   └── 02_data_and_routes.md
│   └── flows/                    # Excalidraw v2 diagrams + README
├── showcase/
│   ├── demo.html                 # Standalone interactive flow simulator
│   ├── FlowSimulator.tsx         # React + TS + Tailwind component
│   └── portfolio-meta.json       # GitHub/portfolio metadata
├── BOT/
│   ├── manage.py                 # Django entrypoint (DJANGO_SETTINGS_MODULE=core.settings)
│   ├── db.sqlite3                # Committed SQLite DB (see audit — purge & rotate)
│   ├── chromedriver1.exe / .exe / msedgedriver.exe
│   ├── core/                     # settings.py, urls.py, wsgi.py, asgi.py
│   ├── app/                      # views.py (endpoints), urls.py, admin.py
│   ├── templates/                # base.html, generating.html, rating.html, add_proxy.html
│   ├── Generator/
│   │   ├── models.py             # Account, Category
│   │   ├── Services/generator.py # Signup state machine + clear_unverfied_accounts
│   │   ├── Services/mechanizm.py # IamHuman warm-up helpers (unused)
│   │   ├── Data/                 # names.txt, useragent.txt, accounts_data/
│   │   └── media/                # Error.PNG, googleLogo.PNG
│   ├── Proxy/
│   │   ├── models.py             # Proxy + ProxyManager.checkVerfied()
│   │   └── Services/proxy.py     # Unique/random proxy selection
│   ├── Rate/
│   │   ├── models.py             # RateLog
│   │   └── Services/rate.py      # RateCreator, review flow, screen templates
│   ├── gologin/
│   │   ├── models.py             # goLogin(token)
│   │   └── Services/             # goLogin.py, gologin_lib.py (HTTP client)
│   ├── sms_activate/
│   │   ├── models.py             # Number
│   │   └── Services/SMSPVA.py    # SMS-Activate HTTP client
│   ├── VPN/
│   │   ├── models.py             # VPN template record
│   │   └── Services/VPNSwapper.py# Desktop VPN switcher + ipify check
│   ├── extensionsManager/        # CRX download/convert/extract
│   └── gologin_lib.py            # Duplicate of gologin/Services/gologin_lib.py
└── test.py / test.txt / tasks.txt / tests.txt   # Scratch files (see audit)
```

---

## Quick Start (Archived Reference)

> Windows desktop session required for real runs: `uc.Chrome` uses `chromedriver1.exe` (Chrome 122), and PyAutoGUI needs an unlocked screen with focus.

**Inferred dependencies** (no `requirements.txt` exists in the repo):

```bash
pip install django==5.0 django-jazzmin selenium undetected-chromedriver \
            pyautogui opencv-python requests psutil Pillow
```

**Database & server:**

```bash
cd BOT
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

> Before running: remove the committed `BOT/db.sqlite3` or rotate its credentials, insert a GoLogin token into `gologin_gologin`, create at least one `Proxy` row (or upload via `/proxy`), and set the SMS-Activate token — currently hardcoded in `BOT/Generator/Services/generator.py:25` (see `docs/PRE_PUBLISH_AUDIT.md`).

**Endpoints**

| Method | Path | Handler | Purpose |
| --- | --- | --- | --- |
| GET | `/generate` | `generteView.get` | Account generation form |
| POST | `/generate_start` | `generteView.post` | Run generation batch (JSON body) |
| GET | `/rate` | `RateView.get` | Review campaign form |
| POST | `/rate_start` | `RateView.post` | Run review batch (multipart with `file`) |
| GET/POST | `/proxy` | `uploadProxy` | Upload proxies (`IP:Port:user:pass` per line) |
| — | `/admin/` | Django admin (Jazzmin) | Inspect operational models |

---

## Demo Showcase

![google-account-orchestrator — Standard Account Flow animated simulation](showcase/demo-simulator.svg)

- **Animated simulation SVGs (GitHub-safe):** [`showcase/demo-simulator.svg`](showcase/demo-simulator.svg) (Standard Account Flow), [`showcase/demo-review-flow.svg`](showcase/demo-review-flow.svg) (Review Campaign Burst), and [`showcase/demo-recovery-flow.svg`](showcase/demo-recovery-flow.svg) (Failure & Recovery Path) — pure SVG + SMIL, no scripts or external assets.
- **Interactive simulator (no build step):** open [`showcase/demo.html`](showcase/demo.html) directly in a browser — pick Standard Account Flow, Review Campaign Burst (Paced Batch), or Failure & Recovery, then Play/Pause/Reset with live packet animation and event log.
- **Portfolio embed:** import [`showcase/FlowSimulator.tsx`](showcase/FlowSimulator.tsx) into `belal-hassan.com` (React + TypeScript + Tailwind, zero animation libraries).
- **Static diagram suite:** see [`docs/flows/README.md`](docs/flows/README.md) for the four Excalidraw v2 diagrams.
- **Optional GIF slot:** record the first ~15s of `showcase/demo.html` running the Standard Account Flow and drop it at `showcase/demo.gif`.

<details>
<summary><strong>Scenario 2 — Review Campaign Burst (Paced Batch)</strong> · animated SVG</summary>

![google-account-orchestrator — Review Campaign Burst animated simulation](showcase/demo-review-flow.svg)

</details>

<details>
<summary><strong>Scenario 3 — Failure &amp; Recovery Path</strong> · animated SVG</summary>

![google-account-orchestrator — Failure & Recovery Path animated simulation](showcase/demo-recovery-flow.svg)

</details>

---

## Known Limitations & Pre-Publish Checklist

- Synchronous blocking views and `time.sleep` pacing; no job queue, background workers, or concurrency control.
- Windows-only drivers and hardcoded backslash paths; `version_main = 122` pins Chrome compatibility.
- No automated tests, no `requirements.txt`, no `LICENSE`, no authentication/CSRF protection on mutating endpoints.
- Several dormant bugs are documented in [`docs/PRE_PUBLISH_AUDIT.md`](docs/PRE_PUBLISH_AUDIT.md) (literal `'state' == "Done"`, proxy password attribute typo, duplicate `elif rand == 5`, template vs. plain-response mismatch).
- Live credentials and a populated database exist in git history — rotate and purge **before** publishing.

Detailed architecture and contracts: [`docs/PROJECT_CONTEXT.md`](docs/PROJECT_CONTEXT.md).
