<p align="center">
  <img src="assets/banner.svg" alt="PDF Arsenal" width="820">
</p>

<h1 align="center">PDF Arsenal</h1>
<p align="center"><em>"Every byte handcrafted. Every payload purposeful."</em></p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-58a6ff" alt="MIT License">
  <img src="https://img.shields.io/badge/python-3.8%2B-3fb950?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/framework-Flask%203-000000?logo=flask&logoColor=white" alt="Flask 3">
  <img src="https://img.shields.io/badge/payloads-11%20(01--11)-bc8cff" alt="11 payloads">
  <img src="https://img.shields.io/badge/PDF%20libs-none-f778ba" alt="Zero PDF deps">
  <img src="https://img.shields.io/badge/scope-authorized%20testing%20only-f85149" alt="Authorized testing only">
</p>

<p align="center">
  A zero-dependency PDF weapons lab for red teams.<br>
  From harmless alert canaries to <b>zero-JavaScript credential exfil forms</b> — every byte generated from raw PDF 1.4 primitives, no <code>reportlab</code>, no <code>fpdf</code>, no magic.
</p>

---

> [!WARNING]
> **PDF Arsenal is an offensive security tool.** Generated payloads are designed to probe
> and exploit PDF viewers, document gateways, and upload handlers. Use it **only** within
> the explicit scope of a signed penetration-testing agreement on infrastructure you are
> authorized to assess. You are solely responsible for any damage, data loss, or abuse
> resulting from misuse.

## ✨ What you get

- 📄 **11 weaponized PDFs** — numbered `01`–`11` by impact: from a 1 KB alert-box PoC to AcroForm credential-exfil pages that need **zero JavaScript**.
- 🧱 **Zero PDF dependencies** — every byte is handcrafted from the PDF 1.4 spec. No `reportlab`, no `fpdf`, no `PyPDF2`. Just Python stdlib + Pillow (logos only).
- 🎨 **Beautiful dark-mode Web UI** — single-page Flask app with real-time path validation, drag-and-drop logo uploads, live tagging, and "Test All Conditions" one-click fan-out.
- 🗂️ **Reusable across engagements** — all target data (Collaborator, redirect, company, alert text, logo) is injected at generation time; nothing is baked into the source.
- 📦 **ZIP-ready deliverables** — one click bundles every selected payload plus a `manifest.json` into an archive for your report.
- 🧪 **Self-contained demos** — the JS dialog payloads replay captured input locally, so you can prove credential capture on an air-gapped laptop with no Collaborator at all.

## 🧠 What you can test

<table>
<tr><td>

- **JavaScript execution**
  - `app.alert`
  - `app.response` (prompt / masked)
- **Mail-client interface**
  - `app.mailMsg` exfil

</td><td>

- **URI Action canaries**
  - Zero-JS click callbacks
- **Link-annotation redirects**
  - Invisible full-page overlays
  - Three variants (demo / custom / OOB)

</td><td>

- **Native AcroForm fields**
  - Username + masked password
  - `SubmitForm` POST exfil
  - Discrete IP grab (no fields)
  - URL-encoded (Flags 0)
  - HTML-encoded (Flags 4)

</td></tr>
</table>

See **[DOCUMENTATION.md](DOCUMENTATION.md)** for the full payload reference, PDF construction details, and the API surface.

## 📸 The UI

<p align="center">
  <img src="assets/screenshot.png" alt="PDF Arsenal web UI — dark theme with target configuration sidebar, output directory, logo upload, and payload selection" width="900">
</p>

<p align="center">
  <sub>
    Left: target configuration, absolute-path validator, drag-and-drop logo upload, and the collapsible payload catalog with a one-click <b>Test All Conditions</b> toggle.<br>
    Right: live results grid, grouped by category, with per-file download links.
  </sub>
</p>

## 📋 Payload catalog

Payloads are numbered by impact severity. `01` proves JS execution; `10`–`11` exfiltrate credentials through **native PDF forms with no JavaScript required**.

| #  | Payload | Mechanism | Requires JS | Needs Collaborator |
|:--:|---------|-----------|:-----------:|:------------------:|
| 01 | Custom JS Alert         | `app.alert()`                     | ✅ |  — |
| 02 | URI Action Canary       | Link annotation                   |  — | ✅ |
| 03 | Username Capture        | `app.response()`                  | ✅ |  — |
| 04 | Credential Capture      | `app.response()` ×2 (masked)      | ✅ |  — |
| 05 | Redirect (Wikipedia)    | Link annotation                   |  — |  — |
| 06 | Redirect (Custom URL)   | Link annotation                   |  — |  — |
| 07 | Redirect (Collaborator) | Link annotation                   |  — | ✅ |
| 08 | Discrete IP Grab        | AcroForm `SubmitForm` (no fields) |  — | ✅ |
| 09 | Mail Client Exfil       | `app.mailMsg()`                   | ✅ |  — |
| 10 | Login Form Exfil        | AcroForm POST (URL-encoded)       |  — | ✅ |
| 11 | Login Form Exfil (HTML) | AcroForm POST (`Flags 4`)         |  — | ✅ |

> 💡 Why two form payloads? Some viewers (Chromium's PDFium, certain Foxit builds) only accept one of the two encodings. Ship both; whichever lands in your Collaborator wins.

## 💻 Supported platforms

Any system with **Python 3.8+**. The Flask UI runs on `127.0.0.1` by default — no public exposure needed.

| Platform | Status | Notes |
| --- | :---: | --- |
| macOS (Intel / Apple Silicon) | ✅ | `open` auto-opens the output folder |
| Linux (any distro)            | ✅ | `xdg-open` auto-opens the output folder |
| Windows (WSL2)                | ✅ | Recommended on Windows hosts |
| Windows (native)              | ⚠️ | Core works; folder auto-open falls back to manual |

**Minimum:** Python 3.8 · ~20 MB disk · any free localhost port.

## 🚀 Quick start

```bash
git clone https://github.com/JaviHax/PDF-Arsenal.git
cd PDF-Arsenal
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py 5001
```

Open **<http://127.0.0.1:5001>** and you're in. The port argument is optional; the default is `5000`.

<details>
<summary><b>One-liner (no venv, user install)</b></summary>

```bash
pip install --user flask Pillow && python3 app.py 5001
```
</details>

<details>
<summary><b>Dev mode (Werkzeug debugger + auto-reload)</b></summary>

```bash
PDF_ARSENAL_DEBUG=1 python3 app.py 5001
```

> ⚠️ Only run with the debugger enabled on a machine you control. Werkzeug's interactive debugger is equivalent to RCE if it is ever reachable from the network.
</details>

## 🧭 Using it

1. **Target config** — fill in Collaborator URL, optional redirect URL, and the client company name (used in dialog titles and page text).
2. **Output directory** — paste an **absolute path** where PDFs land. The field validates in real time (green = exists · orange = will be created · red = broken).
3. **Logo** — drag-and-drop a PNG/JPG into the upload tile if you want it embedded in the AcroForm payloads (`10`, `11`). 60×60 in the top-right of the fake login page.
4. **Pick payloads** — expand a category and tick what you need, or flip **"Test All Conditions"** to generate every applicable payload at once.
5. **Generate** or **Download ZIP** — the Generate button writes PDFs + `manifest.json` to disk; Download ZIP streams the same bundle as an archive named `pdf_arsenal_<company>.zip`.

## 🧪 Payload deep-dive

Everything below is spoiler-collapsed. Open what you need, close what you don't.

<details>
<summary><b>🔔 01 — Custom JS Alert</b></summary>

- **Mechanism:** `app.alert()` fired from an `/OpenAction` JavaScript action.
- **When to use it:** Fastest proof that JS executes in the target viewer. Nothing leaves the host.
- **Evidence:** Screenshot of the modal.
</details>

<details>
<summary><b>🐤 02 — URI Action Canary (No JS)</b></summary>

- **Mechanism:** Full-page invisible `Link` annotation with a `/URI` action.
- **When to use it:** You want to know whether the viewer follows PDF-spec URI actions even with JS disabled, and you'd like a silent heartbeat.
- **Evidence:** Collaborator interaction log on click.
</details>

<details>
<summary><b>👤 03 / 04 — Dialog Phishing (Self-Contained)</b></summary>

- **Mechanism:** `app.response()` dialogs capture user input, `app.alert()` plays it back.
  - **03** — username only.
  - **04** — username + masked password (`bPassword: true`).
- **When to use it:** Prove credential capture **without** touching Collaborator — perfect for air-gapped demos or quick client meetings.
- **Evidence:** Screenshots of the prompt, the user's typed input, and the playback alert.
</details>

<details>
<summary><b>↩️ 05 / 06 / 07 — Link Annotation Redirects</b></summary>

- **Mechanism:** Full-page invisible `/Link` annotation. The whole page is one clickable overlay.
  - **05** — Wikipedia's "Phishing" article (clean, safe demo).
  - **06** — Any URL you specify.
  - **07** — Your Collaborator (generates an HTTP hit with the viewer's User-Agent + headers).
- **Evidence:** Browser navigation; Collaborator hit for `07`.
</details>

<details>
<summary><b>🛰️ 08 — Discrete IP Grab</b></summary>

- **Mechanism:** Single AcroForm push button → `SubmitForm` POST to Collaborator. No input fields, no navigation, PDF stays open.
- **When to use it:** Quietly collect source IP, User-Agent, and headers while the victim sees nothing change.
- **Evidence:** Collaborator POST log with the victim's IP and headers.
</details>

<details>
<summary><b>📧 09 — Mail Client Exfil</b></summary>

- **Mechanism:** `app.response()` captures creds, `app.mailMsg()` hands them to the system mail handler.
- **When to use it:** Demonstrate PDF → OS mail-handler coupling in viewers that honor `app.mailMsg`.
- **Evidence:** Screenshot of the mail client popping with the captured data in the body.
</details>

<details>
<summary><b>🔐 10 / 11 — AcroForm Credential Exfil</b></summary>

- **Mechanism:** Native PDF `/Tx` fields (username + masked password) with a `SubmitForm` button. **Zero JavaScript.** If a logo is uploaded, it is embedded in the top-right corner.
  - **10** — URL-encoded submit.
  - **11** — HTML-encoded submit (`Flags 4`).
- **When to use it:** Target viewers with JavaScript disabled (think modern Chrome PDFium, strict enterprise readers). Ship both `10` and `11` — some viewers only accept one of the two encodings.
- **Evidence:** Collaborator POST showing `username=...&password=...` in the body.
</details>

## 🏗️ Architecture

```mermaid
flowchart LR
  user([Pentester]) -->|localhost:5000| ui[Web UI<br/>templates/index.html]
  ui -->|fetch /catalog| routes
  ui -->|POST /generate| routes
  subgraph app["Flask (app.py)"]
    routes["Routes · /, /catalog<br/>/generate · /download-zip<br/>/validate-dir · /open-folder"]
  end
  routes -->|config dict| engine
  subgraph eng["PDF engine (pdf_engine.py)"]
    engine[generate_all] --> builders
    builders["PDFBuilder<br/>+ 5 low-level builders"]
    builders --> catalog[(PAYLOAD_CATALOG)]
    catalog --> builders
  end
  builders -->|raw %PDF-1.4 bytes| disk[(Output dir<br/>+ manifest.json)]
  disk -.->|delivered to target| victim([Victim viewer])
  victim -.->|SubmitForm / URI| oob([Collaborator / OOB])
```

**Stack:** Python 3.8+ · Flask 3 · Pillow (logo embedding only) · **No external PDF libraries.** Every PDF is assembled from raw `%PDF-1.4` bytes with a hand-rolled cross-reference table and trailer.

### Component map

| File | Role |
| --- | --- |
| [`app.py`](app.py) | Flask routes: UI, catalog JSON, generation, ZIP download, directory validation, open-folder shim |
| [`pdf_engine.py`](pdf_engine.py) | `PDFBuilder`, five low-level builders (JS / annot / button / form / content), seven payload generators, `PAYLOAD_CATALOG`, `generate_all`, `create_zip` |
| [`templates/index.html`](templates/index.html) | Single-page dark UI: payload accordion, config sidebar, results grid, real-time validation |
| `uploads/` | Runtime logo cache (gitignored) |
| `assets/` | Repo images (banner, future screenshots) |

Every PDF structure in the engine is documented object-by-object in **[DOCUMENTATION.md § PDF Construction Details](DOCUMENTATION.md#pdf-construction-details)**.

## 🧩 Adding your own payload

The engine is intentionally boring to extend. In order:

1. **Builder** — reuse one of the five in `pdf_engine.py`, or write a new one if you need a new PDF structure.
2. **Generator** — a function returning `{filename: {desc, category, data}}`. Call your builder here.
3. **Orchestrate** — add the generator call to the `generators = [...]` list in `generate_all()`.
4. **Catalog** — append a payload entry to `PAYLOAD_CATALOG` with `label`, `short`, `detail`, and the `requires_*` / `uses_logo` tags.
5. **Done** — the UI reads the catalog on load and renders your payload automatically. No template edits.

Full step-by-step in **[DOCUMENTATION.md § Extending the Tool](DOCUMENTATION.md#extending-the-tool)**.

## 📖 Documentation

| File | Purpose |
| --- | --- |
| [README.md](README.md)                   | You're reading it |
| [DOCUMENTATION.md](DOCUMENTATION.md)     | Full technical reference — PDF construction, every object, every flag, every endpoint |
| [LICENSE](LICENSE)                       | MIT |

## 🤝 Contributing

PRs are welcome. Bug reports: please include the **target viewer, version, and host OS** and (if safe) a sanitized sample. Do **not** include real Collaborator tokens, client names, or anything you can't publish.

## ⚠️ Disclaimer

PDF Arsenal is published under the MIT license for **authorized security research and red-team engagements only**. The author does not condone and is not responsible for unauthorized use. Do not test these payloads against systems, documents, or users you do not have **written permission** to assess.

## 📜 License

[MIT](LICENSE) © JaviHax

