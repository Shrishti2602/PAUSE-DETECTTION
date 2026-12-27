# PAUSE-DETECTTION

**Don't just detect danger. Help people avoid it.**

PAUSE is a privacy-first, explainable scam-indicator and incident-response web application. It supports message analysis, browser-side screenshot OCR, URL structure inspection, multi-select incident intake, PII review/redaction, multilingual UI (English, Hindi, Kannada, Tamil, Telugu), incident-specific recovery guidance, illustrative scam education and a Trust Centre.

## Important honesty and safety boundaries

- Detection is **rule-based heuristic analysis**, not a trained ML model and not a probability of fraud.
- A low score or absence of warnings never proves a message or site is safe.
- URL inspection is structural only. The app does not open URLs, follow redirects, fetch user-controlled URLs on the server, or query live reputation feeds.
- Screenshot OCR is run in the browser with Tesseract.js. OCR accuracy varies; review and edit extracted text.
- PII matching is pattern-based and can miss information or produce false positives. Never paste passwords, UPI PINs, CVVs, full card details or OTPs. Review the redaction list carefully.
- This local MVP does not intentionally persist submitted content. For production, add a reviewed privacy notice, HTTPS, authentication/rate limiting as appropriate, monitoring without content logging, and a threat-intelligence provider with a documented privacy contract.
- Chrome extension is an experimental click warning, not a full navigation firewall and not a guarantee that every link is intercepted.

## Project layout

```text
PAUSE-DETECTTION/
  backend/
    app/main.py
    app/services/                 # existing heuristic detectors + recovery engine
    tests/test_api.py
    requirements.txt
  frontend/
    public/pause-mark.svg
    src/App.jsx                   # responsive application and all user flows
    src/App.css
    src/index.css
    src/services/api.js
    package.json
  extension/                      # experimental Chrome MV3 prototype
  README.md
  RUN-WINDOWS.md
```

## Run on Windows (PowerShell)

Open VS Code with the **PAUSE-DETECTTION** folder as the project root. Use two terminals.

### Terminal 1 — Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Check `http://127.0.0.1:8000/` and API docs at `http://127.0.0.1:8000/docs`.

### Terminal 2 — Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173/`.

### Tests

Backend (with backend venv activated):

```powershell
cd backend
pytest -q
```

Frontend:

```powershell
cd frontend
npm run lint
npm run build
```

## Main workflows

1. **Message:** paste text. Browser-side PII patterns are highlighted; user selects masks and explicitly confirms before the sanitized text is sent.
2. **Screenshot:** OCR runs locally; extracted text is editable and follows the same PII review flow.
3. **URL:** structure-only check. It never fetches the URL.
4. **Incident:** select multiple incident categories; backend returns multiple action plans. Avoid adding secret details to free text.
5. **Report:** copy report text or download a TXT report. The report distinguishes heuristic indicators from verified facts.

## India financial cyber fraud

If money was lost, contact your bank/payment provider immediately. Call **1930** promptly and report at the National Cyber Crime Reporting Portal: https://cybercrime.gov.in/ . Preserve transaction IDs and evidence. Do not pay anyone promising guaranteed recovery.

## Research basis

The product's indicator categories reflect common warning signs described by the US Consumer Financial Protection Bureau: pressure to act quickly, requests for money or personal information, impersonation, and unusual payment methods. Tesseract is used for local OCR; its project documentation describes its privacy policy. The application follows a cautious design: structural URL checks only, no server-side URL fetching, transparent limits, and no unsupported accuracy claims.

References:
- CFPB, classic warning signs of fraud and scams: https://www.consumerfinance.gov/ask-cfpb/what-are-some-classic-warning-signs-of-possible-fraud-and-scams-en-2094/
- Tesseract OCR: https://github.com/tesseract-ocr/tesseract
- Tesseract.js: https://github.com/naptha/tesseract.js
- India National Cyber Crime Reporting Portal: https://cybercrime.gov.in/
- India cybercrime helpline information: https://www.cybercrime.gov.in/
