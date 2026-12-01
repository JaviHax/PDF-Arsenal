# PDF Arsenal - Technical Documentation

## Overview

PDF Arsenal is a Flask web application that generates crafted PDF files for authorized penetration testing. It builds PDFs from raw PDF specification primitives (objects, xref tables, trailers) without any external PDF libraries. Every payload is a self-contained PDF file that exploits native PDF features: JavaScript execution, link annotations, AcroForm fields, and SubmitForm actions.

The tool is designed to be reusable across engagements. All target-specific values (Collaborator URL, redirect URL, company name, alert text, logo) are injected at generation time through the web UI. No engagement-specific data is hardcoded.

## Architecture

```
pdf-arsenal/
  app.py              # Flask web application (routes, file handling)
  pdf_engine.py        # PDF generation engine (builders, generators, catalog)
  requirements.txt     # Python dependencies (flask, Pillow)
  templates/
    index.html         # Single-page web UI (dark theme, accordion layout)
  uploads/             # Created at runtime for logo storage
  .gitignore           # Excludes venv, output, uploads, generated PDFs
```

### Component Breakdown

**pdf_engine.py** (core engine, ~640 lines)

This file contains everything related to PDF construction and payload generation. It is split into four sections:

1. **PDFBuilder class** (lines 13-50): Low-level PDF assembler. Maintains a list of numbered PDF objects, then builds the final byte stream with proper xref table and trailer. Every PDF in the tool is built through this class.

2. **Builder functions** (lines 53-210): Five functions that construct specific PDF structures:
   - `_build_js_pdf(js_code, page_lines)` -- PDF with OpenAction JavaScript. Used by alert, dialog, and exfil payloads.
   - `_build_annot_pdf(target_url, page_lines)` -- PDF with a full-page invisible Link annotation. Used by redirect and canary payloads.
   - `_build_button_pdf(submit_url, button_label, page_lines)` -- PDF with a single AcroForm push button that fires SubmitForm. No input fields. Used by the IP grab payload.
   - `_build_form_pdf(submit_url, page_lines, company, logo_data)` -- PDF with AcroForm text fields (username, password) and a submit button. Optionally embeds a logo image. Used by form exfil payloads.
   - Helper functions: `_escape_pdf_string()`, `_escape_js()`, `_build_page_content()`.

3. **Generator functions** (lines 213-340): Six functions that produce payload dictionaries. Each returns `{filename: {desc, category, data}}`. The generators are:
   - `gen_alert_payloads(alert_text, company)` -- Payload 01
   - `gen_canary_payloads(collaborator)` -- Payload 02
   - `gen_dialog_phish_payloads(company)` -- Payloads 03-04
   - `gen_redirect_payloads(redirect_url, collaborator, company)` -- Payloads 05-07
   - `gen_ip_grab_payloads(collaborator, company)` -- Payload 08
   - `gen_dialog_exfil_payloads(collaborator, company)` -- Payload 09
   - `gen_form_payloads(collaborator, company, logo_data)` -- Payloads 10-11

4. **PAYLOAD_CATALOG** (lines 345-530): A nested dictionary that defines every payload with its metadata for the web UI. Each entry includes: label, short description, detailed description of what happens when the payload executes, and boolean tags (requires_js, requires_collaborator, requires_redirect_url, uses_logo). The catalog drives the accordion UI and the "Test All Conditions" toggle.

5. **generate_all(config)** and **create_zip(results, output_dir)** (lines 540-640): Orchestration functions. `generate_all` calls all generators, filters by selected payloads, writes PDFs to disk, and creates a manifest.json. `create_zip` packages results into a ZIP archive.

**app.py** (Flask application, ~183 lines)

Routes:
- `GET /` -- Serves the web UI
- `GET /catalog` -- Returns the full payload catalog as JSON (the UI fetches this on load to build the accordion)
- `POST /validate-dir` -- Real-time directory path validation (checks if path is absolute, if it exists, if parent exists)
- `POST /generate` -- Generates selected payloads to the specified output directory. Accepts form data with all config fields plus optional logo file upload. Returns JSON with grouped results.
- `POST /download-zip` -- Same as generate but returns a ZIP file download
- `GET /download/<filename>` -- Download a single generated PDF
- `GET /open-folder` -- Opens the output directory in the system file manager (xdg-open/open)

**templates/index.html** (web UI, ~640 lines)

Single-page application with dark theme (GitHub-style colors). Layout is a two-column grid:

Left sidebar (460px):
- **Target Configuration**: Collaborator URL, Redirect URL, Company Name, Custom Alert Text
- **Output Directory**: Text input with real-time validation (green/orange/red status). Must be an absolute path. Validates against the server via `/validate-dir` with 400ms debounce.
- **Logo Upload**: Drag-and-drop or click file picker for PNG/JPG. Shows preview. Only affects payloads tagged "Uses Logo" (the AcroForm form payloads 10-11).
- **Payload Selection**: Accordion-style categories that expand to show individual payloads. Each payload has a checkbox, label, detailed description paragraph, and colored tags (JavaScript, No JS, Collaborator, Redirect URL, Uses Logo). "Test All Conditions" toggle selects/deselects all with live counter and indeterminate state.
- **Actions**: Generate button (AJAX POST), Download ZIP button

Right panel:
- Results grouped by category with download links and "Open folder" link

The UI fetches `/catalog` on page load and dynamically builds the accordion from the catalog data. Payload selection is sent as `selected_payloads` form field values.

## Payload Reference

All payloads are numbered 01-11 by impact severity (lowest first).

### 01 - alert_custom.pdf
- **Category**: JavaScript Alert
- **Mechanism**: `app.alert()` via OpenAction JavaScript
- **Requires**: JavaScript enabled in viewer
- **What it does**: On PDF open, displays a modal alert dialog with custom text (or default PoC message). Proves JavaScript execution in the document viewer context.
- **Evidence**: Screenshot of the alert dialog

### 02 - canary_uri_action.pdf
- **Category**: Canary / Recon
- **Mechanism**: Link annotation with URI Action
- **Requires**: Collaborator URL
- **What it does**: Full-page invisible link annotation. When the user clicks anywhere on the document, the browser navigates to the Collaborator URL. No JavaScript involved.
- **Evidence**: Collaborator interaction log

### 03 - dialog_username_playback.pdf
- **Category**: JS Dialog Phishing
- **Mechanism**: `app.response()` + `app.alert()` via OpenAction JavaScript
- **Requires**: JavaScript enabled in viewer
- **What it does**: On PDF open, displays a native-looking dialog prompting for username. After input, displays the captured value back in a second alert. Self-contained, no network.
- **Evidence**: Screenshots of the prompt dialog, typed input, and playback alert

### 04 - dialog_creds_playback.pdf
- **Category**: JS Dialog Phishing
- **Mechanism**: `app.response()` (x2) + `app.alert()` via OpenAction JavaScript
- **Requires**: JavaScript enabled in viewer
- **What it does**: Two-step dialog: asks for username, then password (masked field via bPassword:true). Displays both captured values in a third alert.
- **Evidence**: Screenshots of both prompts and the playback alert showing both credentials

### 05 - redirect_wikipedia.pdf
- **Category**: Link Annotation Redirect
- **Mechanism**: Full-page invisible Link annotation
- **Requires**: Nothing (always generated)
- **What it does**: Entire page is an invisible link to Wikipedia's Phishing article. Click anywhere and the browser navigates. Clean demo safe to show without exposing Collaborator.
- **Evidence**: Screenshot of browser navigating to Wikipedia

### 06 - redirect_custom_url.pdf
- **Category**: Link Annotation Redirect
- **Mechanism**: Full-page invisible Link annotation
- **Requires**: Redirect URL field populated
- **What it does**: Same as 05 but targets the custom redirect URL you specify.
- **Evidence**: Screenshot of browser navigating to the target URL

### 07 - redirect_collaborator.pdf
- **Category**: Link Annotation Redirect
- **Mechanism**: Full-page invisible Link annotation
- **Requires**: Collaborator URL
- **What it does**: Same as 05 but targets Collaborator. Click generates an HTTP hit with the user's browser headers.
- **Evidence**: Collaborator interaction log with IP, User-Agent, timestamp

### 08 - ip_grab_button.pdf
- **Category**: Discrete IP Grab
- **Mechanism**: AcroForm push button with SubmitForm action
- **Requires**: Collaborator URL
- **What it does**: Displays a "View Document" button. When clicked, fires an HTTP POST to Collaborator via the native PDF SubmitForm action. No form fields, no data submitted, no redirect, no JavaScript. The PDF stays open. Collaborator logs the source IP, User-Agent, and all request headers.
- **Evidence**: Collaborator interaction log showing POST request with victim's IP

### 09 - dialog_exfil_mailmsg.pdf
- **Category**: JS Dialog + Mail Exfil
- **Mechanism**: `app.response()` + `app.mailMsg()` via OpenAction JavaScript
- **Requires**: JavaScript enabled in viewer
- **What it does**: Prompts for username and password via dialogs, then calls app.mailMsg() to trigger the system's mail client with the captured credentials as the message body. Even if the email client opens visibly, it demonstrates the PDF can interface with the mail handler.
- **Evidence**: Screenshot of the mail client launching with captured data

### 10 - form_exfil_creds.pdf
- **Category**: AcroForm Credential Exfil
- **Mechanism**: AcroForm text fields + SubmitForm action
- **Requires**: Collaborator URL
- **What it does**: Renders a fake "Session Expired" login form with native PDF form fields (username in plain text, password masked with dots). "Sign In" button fires SubmitForm POST to Collaborator with the form data as URL-encoded key=value pairs. No JavaScript. If a logo was uploaded, it appears in the top-right corner (60x60).
- **Evidence**: Collaborator shows HTTP POST with username=X&password=Y in the body
- **Logo**: If uploaded, embedded in this payload

### 11 - form_exfil_html.pdf
- **Category**: AcroForm Credential Exfil
- **Mechanism**: AcroForm text fields + SubmitForm action (HTML encoding, Flags 4)
- **Requires**: Collaborator URL
- **What it does**: Same login form as 10, but uses HTML encoding for the SubmitForm action. Some PDF viewers handle this encoding differently. If 10 does not hit Collaborator, try this one.
- **Evidence**: Collaborator shows HTTP POST on /form-exfil-html
- **Logo**: If uploaded, embedded in this payload

## PDF Construction Details

Every PDF is built from scratch using the `PDFBuilder` class. The structure follows the PDF 1.4 specification:

1. **Header**: `%PDF-1.4` followed by a binary comment to signal binary content
2. **Objects**: Numbered PDF objects (Catalog, Pages, Page, Font, Content Stream, etc.)
3. **Cross-reference table**: Byte offsets of each object
4. **Trailer**: Points to the root Catalog object

### JavaScript Payloads (01, 03, 04, 09)
Use an OpenAction entry in the Catalog that references a JavaScript action object:
```
/OpenAction << /Type /Action /S /JavaScript /JS (...) >>
```
The JavaScript executes when the PDF is opened. The viewer's JS engine must be enabled.

### Link Annotation Payloads (02, 05, 06, 07)
Use a Link annotation covering the full page area `[0 0 612 792]` with an invisible border `[0 0 0]`:
```
/Annots [<< /Type /Annot /Subtype /Link /Rect [0 0 612 792]
            /Border [0 0 0] /A << /S /URI /URI (...) >> >>]
```
No JavaScript required. The browser navigates when the user clicks.

### AcroForm Payloads (08, 10, 11)
Use native PDF form fields (Widget annotations) with a SubmitForm action:
```
/AcroForm << /Fields [...] /DR << /Font << /F1 ... >> >> >>
/A << /S /SubmitForm /F (https://collaborator/...) /Flags 4 >>
```
Flags 4 means HTML-encoded POST. The form data is sent as `username=X&password=Y`. No JavaScript.

### Logo Embedding (10, 11 only)
When a logo is uploaded, it is converted to JPEG via Pillow, then embedded as an XObject Image:
```
/XObject << /Logo << /Type /XObject /Subtype /Image ... /Filter /DCTDecode >> >>
```
Drawn in the content stream at 60x60 pixels in the top-right corner: `q 60 0 0 60 480 710 cm /Logo Do Q`

## Configuration Variables

| Variable | Required | Used By | Description |
|----------|----------|---------|-------------|
| Collaborator URL | For payloads 02, 07, 08, 09, 10, 11 | Canary, redirect, IP grab, exfil, forms | Burp Collaborator or similar OOB receiver |
| Redirect URL | For payload 06 | Custom redirect | Any URL to redirect the victim to |
| Company Name | Optional | All payloads | Customizes dialog titles and page text |
| Custom Alert Text | Optional | Payload 01 | Custom message for the alert dialog |
| Output Directory | Required | All | Absolute path where PDFs are written |
| Logo | Optional | Payloads 10, 11 | PNG/JPG image embedded in form payloads |

## API Endpoints

### POST /generate
Generates PDFs to disk.

**Form fields:**
- `collaborator` (string) -- Collaborator domain
- `redirect_url` (string) -- Custom redirect URL
- `company` (string) -- Company name for text customization
- `alert_text` (string) -- Custom alert message
- `output_dir` (string, required) -- Absolute path
- `selected_payloads` (list) -- Filenames to generate (empty = all)
- `logo` (file) -- Optional logo image

**Response:**
```json
{
  "success": true,
  "total": 11,
  "output_dir": "/absolute/path",
  "grouped": {
    "alert": [{"filename": "01_alert_custom.pdf", "desc": "...", "size": 1234}],
    ...
  }
}
```

### POST /download-zip
Same parameters as /generate. Returns a ZIP file containing all generated PDFs plus a manifest.json.

### POST /validate-dir
**JSON body:** `{"path": "/some/path"}`
**Response:** `{"valid": true/false, "exists": true/false, "resolved": "...", "reason": "..."}`

### GET /catalog
Returns the full PAYLOAD_CATALOG as JSON. The UI fetches this on load.

### GET /download/<filename>?dir=/path
Downloads a single PDF from the specified output directory.

### GET /open-folder?dir=/path
Opens the directory in the system file manager.

## Setup and Running

```bash
cd pdf-arsenal
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py 5001
```

Open `http://127.0.0.1:5001` in a browser.

The port is configurable via CLI argument. Default is 5000.

## Dependencies

- **Flask >= 3.0** -- Web framework
- **Pillow >= 10.0** -- Image processing for logo embedding (converts uploaded images to JPEG for PDF embedding)
- **Python 3.8+** -- Standard library only for PDF construction

No external PDF libraries (reportlab, fpdf, PyPDF) are used. All PDFs are constructed from raw bytes.

## Output Structure

When payloads are generated, the output directory contains:
```
output_dir/
  01_alert_custom.pdf
  02_canary_uri_action.pdf
  03_dialog_username_playback.pdf
  ...
  11_form_exfil_html.pdf
  manifest.json
```

`manifest.json` contains generation metadata:
```json
{
  "generated_at": "2026-11-30T21:00:00.000Z",
  "config": {
    "collaborator": "abc123.oastify.com",
    "redirect_url": "https://example.com",
    "company": "Target Corp",
    "categories": ["alert", "canary", ...]
  },
  "payloads": {
    "01_alert_custom.pdf": {"desc": "...", "category": "alert", "size": 1234},
    ...
  }
}
```

## Extending the Tool

### Adding a new payload

1. Write the PDF builder function in `pdf_engine.py` if a new PDF structure is needed, or reuse an existing builder.
2. Create a generator function that returns `{filename: {desc, category, data}}`.
3. Add the generator call to `generate_all()`.
4. Add the payload entry to `PAYLOAD_CATALOG` with label, short, detail, and tag booleans.
5. The UI automatically picks up new payloads from the catalog.

### Naming convention
Filenames follow `NN_description.pdf` where NN is a zero-padded number indicating impact severity (01 = lowest, highest number = most impactful). Categories retain their grouping but each payload has a global number.

## Security Notice

This tool is for authorized penetration testing only. Generated payloads are designed to demonstrate security risks in PDF document viewers and upload handlers. Use only within the scope of a signed engagement agreement.
