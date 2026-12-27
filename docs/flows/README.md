# Excalidraw Flow Suite — google-account-orchestrator

Four focused, editable Excalidraw v2 diagrams documenting the verified architecture of `google-account-orchestrator` @ `e7bcd89`. All files are pure JSON, use bound text and arrow bindings, and were validated for unique IDs and zero dangling references.

## How to Open

- **Web (no install):** go to [excalidraw.com](https://excalidraw.com) → menu → **Open** → select a `.excalidraw` file.
- **VS Code:** install the **Excalidraw** extension (by `pomdtr`) → open the `.excalidraw` file directly.
- **Obsidian:** works with the Excalidraw plugin (optional).

## Diagram Index

| File | Purpose | Key Layers / Steps | Source Files & Symbols |
| --- | --- | --- | --- |
| [`01_system_architecture.excalidraw`](01_system_architecture.excalidraw) | High-level system architecture: clients, Django control plane, services, runtime, persistence, external APIs | Operator UI + Jazzmin Admin → Views → Generator / RateCreator / Proxy / GoLogin / SMS / VPN → Chrome+Selenium / PyAutoGUI → SQLite, profiles, assets, external APIs | `BOT/core/urls.py`, `BOT/app/urls.py`, `BOT/app/views.py`, `BOT/Generator/Services/generator.py`, `BOT/Rate/Services/rate.py`, `BOT/Proxy/Services/proxy.py`, `BOT/gologin/Services/goLogin.py`, `BOT/sms_activate/Services/SMSPVA.py`, `BOT/VPN/Services/VPNSwapper.py`, `BOT/templates/*.html` |
| [`02_account_generation_lifecycle.excalidraw`](02_account_generation_lifecycle.excalidraw) | End-to-end `/generate_start` lifecycle with error and recovery paths | POST JSON → `generteView.post` → `generator.__init__` → GoLogin profile → proxy selection → Chrome launch → `enter_data` → `Account.create` → SMS `get_number` → OTP poll (`WAIT` / `EARLY_CANCEL_DENIED` / `NO_BALANCE`) → `doneActivate(status=6)` → `Account.verfied=True` → `clear_unverfied_accounts()` | `BOT/app/views.py::generteView.post`, `BOT/Generator/Services/generator.py::generator` (`generate`, `enter_data`, `checkError`, `clear_unverfied_accounts`), `BOT/gologin/Services/goLogin.py::goLogin.getProfile`, `BOT/Proxy/Services/proxy.py::proxy.get_random_unique_proxy`, `BOT/sms_activate/Services/SMSPVA.py::SMS` (`get_number`, `getOTP`, `cancelActivation`, `cancelAll`, `doneActivate`) |
| [`03_review_submission_lifecycle.excalidraw`](03_review_submission_lifecycle.excalidraw) | End-to-end `/rate_start` paced review campaign flow | Multipart POST → `RateView.post` → `RateCreator` token load → verified accounts slice → Chrome profile restore from `use_data` → proxy login via PyAutoGUI → target URL → Reviews tab / Write a review → star tabs + `textarea.PNG`/`postbtn.PNG` matching → `RateLog` → `time.sleep(delay_value)` loop | `BOT/app/views.py::RateView.post`, `BOT/Rate/Services/rate.py::RateCreator` (`start_rate`, `rate`, dormant `profile_create`), `BOT/Generator/models.py::Account`, `BOT/Rate/models.py::RateLog`, `BOT/templates/rating.html` |
| [`04_data_and_state_model.excalidraw`](04_data_and_state_model.excalidraw) | Entity/state model across all six domain apps | `Category → Account ← Proxy`, `Account → RateLog`, file-system profile folder link (`use_data`), standalone `goLogin`, `Number`, `VPN`, account lifecycle states | `BOT/Generator/models.py`, `BOT/Proxy/models.py`, `BOT/Rate/models.py`, `BOT/gologin/models.py`, `BOT/sms_activate/models.py`, `BOT/VPN/models.py`, `BOT/app/admin.py`, `BOT/db.sqlite3` |

## Color Legend (consistent across all diagrams)

| Layer | Fill | Stroke |
| --- | --- | --- |
| Client / UI | `#d0ebff` | `#1971c2` |
| API / Router / Django views | `#d3f9d8` | `#2f9e44` |
| Service / Core logic | `#e5dbff` | `#6741d9` |
| Data / DB / Storage | `#ffe8cc` | `#e8590c` |
| External / Infra | `#f1f3f5` | `#495057` |
| Decision / Error branch | `#ffdeeb` | `#c2255c` |

## Validation

Re-run the read-only validation at any time:

```bash
python3 - <<'PY'
import json, glob
for path in sorted(glob.glob('docs/flows/*.excalidraw')):
    doc = json.load(open(path))
    els = doc['elements']
    ids = {e['id'] for e in els}
    assert doc['type'] == 'excalidraw' and doc['version'] == 2 and els
    assert len(ids) == len(els), 'duplicate ids'
    for e in els:
        assert not e.get('containerId') or e['containerId'] in ids
        for k in ('startBinding', 'endBinding'):
            b = e.get(k)
            if b:
                assert b['elementId'] in ids
    print('OK', path, len(els))
PY
```

> Diagrams intentionally show only verified components — there are no Celery, Redis, Docker, or async queue layers in the repository. Tracking isolation and dormant code paths (e.g., `profile_create`, `VPN Swapper`) are marked with dashed arrows/notes or "unused" labels.
