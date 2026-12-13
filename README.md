# Panoptes

**Panoptes** is a packaged-commodity label inspection and Legal Metrology compliance screening workspace, modernized from the upstream [`abhiramlabs/Metrology-`](https://github.com/abhiramlabs/Metrology-) project (Apache-2.0).

> **Screening & Decision-Support Notice:** Panoptes uses EasyOCR, OpenCV, and deterministic rule checks under the Legal Metrology (Packaged Commodities) Rules, 2011 (PCR 2011). Automated OCR output is screening evidence, not an official government certification or independent legal verdict. Borderline font-height estimates or partial declarations trigger `REVIEW REQUIRED` for manual physical verification.

---

## Architecture

| Layer | Technology | Location | Target Hosting |
|---|---|---|---|
| Web UI | Next.js App Router, React 19, TypeScript (strict), Tailwind CSS v4, shadcn/ui | `web/` | Vercel (`Root Directory: web`) |
| API & OCR | FastAPI, EasyOCR (CPU), OpenCV, ReportLab | `backend/` | Railway (`Root Directory: backend`) |
| Database | SQLAlchemy 2.x + Alembic (`psycopg` v3 for PostgreSQL; SQLite WAL for local unit tests) | `backend/alembic/` | Railway PostgreSQL (private `DATABASE_URL`) |
| File Storage | Private authorized download routes (`/uploads/*`, `/reports/*`, `/api/files/*`) | `PANOPTES_DATA_DIR` | Railway Volume (`/app/data`) |

Legacy entry points (`FRONTEND/`, `app.py`, `streamlit_app.py`) remain preserved in the repository during transition.

### Component and data flow

```mermaid
flowchart LR
    subgraph WEB["web/ (Next.js 16, TypeScript)"]
        SW["ScannerWorkspace<br/>validateAndAttachFile"]
        API["services/api.ts<br/>scanPackage, apiFetch"]
        RV["RuleBreakdown<br/>OcrEvidenceViewer<br/>ReportView"]
    end

    subgraph BE["backend/ (FastAPI, Python 3.12)"]
        ROUTE["routers/inspections.py<br/>scan_package"]
        STG["core/storage.py<br/>validate_and_decode_image"]
        OCR["services/ocr.py<br/>run_ocr_pipeline"]
        SYM["services/ocr.py<br/>detect_symbols"]
        CMP["services/compliance.py<br/>run_compliance_pipeline"]
        PDF["services/reports.py<br/>generate_forensic_pdf_report"]
    end

    DB[("SQLAlchemy<br/>InspectionRecord<br/>SQLite or PostgreSQL")]
    FS[("PANOPTES_DATA_DIR<br/>uploads/ and reports/")]

    SW --> API
    API -->|"POST /api/scan + JWT"| ROUTE
    ROUTE --> STG
    STG -->|"generate_safe_upload_path"| FS
    ROUTE --> OCR
    ROUTE --> SYM
    OCR -->|"text + confidence"| CMP
    SYM --> CMP
    CMP -->|"rules + verdict"| ROUTE
    ROUTE --> DB
    ROUTE --> PDF
    PDF --> FS
    ROUTE -->|"ScanResult JSON"| API
    API --> RV
```

### One scan, step by step

```mermaid
sequenceDiagram
    actor User
    participant UI as ScannerWorkspace
    participant API as api.ts
    participant Route as scan_package
    participant Store as storage.py
    participant OCR as ocr.py
    participant Rules as compliance.py
    participant DB as InspectionRecord
    participant PDF as reports.py

    User->>UI: Choose file or preset
    UI->>UI: Check MIME type and size (10 MB)
    User->>UI: Run inspection
    UI->>API: scanPackage(file, category, area, location)
    API->>Route: POST /api/scan with Bearer JWT
    Route->>Store: validate_and_decode_image & generate_safe_upload_path
    Store-->>Route: Decoded image and upload path
    Route->>Route: compute_sha256 & downscale to 1200 px
    Route->>OCR: run_ocr_pipeline (0, 270, 90 deg) & detect_symbols
    OCR-->>Route: Lines, token boxes, confidence, symbols
    Route->>Rules: run_compliance_pipeline(raw_lines, ocr_data, area, category, symbols)
    Rules-->>Route: PASS, FAIL, REVIEW, or EXEMPT per rule
    Route->>DB: Save InspectionRecord and DoCA-LM-2026 case ID
    Route->>PDF: generate_forensic_pdf_report (Audit_Report PDF)
    Route-->>API: ScanResult JSON
    API-->>UI: Render RuleBreakdown and OcrEvidenceViewer
```

**Notes on the diagrams**
- OCR runs on the server with EasyOCR (`backend/app/services/ocr.py`), not in the browser; an earlier draft assumed browser-side `tesseract.js`.
- `PaddleOCR` is imported in `ocr.py` if installed, but it is not listed in `requirements.txt` or `backend/requirements.txt`, so CPU EasyOCR is the active engine.
- OCR token bounding boxes and confidences are returned in `ScanResult` on `POST /api/scan` (`ScannerWorkspace`), but are not persisted in `InspectionRecord`, so `GET /api/inspections/{id}` (`InspectionDetailView`) cannot show them.
- The legacy `FRONTEND/` UI and Streamlit apps (`app.py`, `streamlit_app.py`) are not part of this flow.

---

## Key Features

- **Responsive Inspection Workspace (`web/`):**
  - `/dashboard`: Real inspection counts, status distribution, recent activity, and sample preset shortcuts.
  - `/inspections/new`: Drag/drop upload, file picker, live camera capture, client-side type/size validation (`PNG`/`JPG`/`WEBP`, max 10 MB), PDP area & jurisdiction inputs, and tracked sample presets.
  - `/inspections/[inspectionId]`: Side-by-side source image with API-returned OCR/symbol bounding-box overlays, rotation controls, extracted text & confidence scores, and 10-rule PCR 2011 breakdown (`PASS`, `FAIL`, `REVIEW REQUIRED`, `EXEMPT`).
  - `/history`: Search, category/status filtering, sorting, pagination, CSV/JSON export, authorized PDF download, and inspector-only deletion.
  - `/reports/[reportId]`: Printable dossier summary with SHA-256 ingestion digest explanation and authorized PDF download.
  - `/rules` & `/advisor`: Configured PCR 2011 rules, Rule 7 Table II thresholds, and keyword-matched screening advisor (explicitly marked as non-authoritative).
- **Security & Authorization (`backend/app/core/security.py`, `backend/app/core/storage.py`):**
  - PBKDF2-HMAC-SHA256 password hashing and HMAC-SHA256 Bearer tokens.
  - Public registration (`POST /api/auth/register`) always assigns `CITIZEN`; `INSPECTOR` accounts are provisioned server-side only.
  - Citizens only access their own inspections, uploaded images, and PDFs; destructive actions (`DELETE`) require `INSPECTOR`.
  - Magic-byte, extension, MIME, and 10 MB size checks; randomized UUID filenames; strict path-traversal guards.

---

## Local Development on Windows 11 (PowerShell)

### 1. Backend Setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt -r backend\requirements-dev.txt
Copy-Item backend\.env.example backend\.env
```

Start the FastAPI backend from `backend/`:

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup (`web/`)

```powershell
Set-Location web
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://127.0.0.1:3000`.

### Optional Local Demo Accounts (Non-Production Only)

By default, no demo user accounts are created automatically. For local Windows development and walkthroughs, set `PANOPTES_SEED_DEMO_ACCOUNTS=true` in `backend/.env` (`PANOPTES_ENV` unset or `development`) and restart the backend to idempotently seed:

| Role | Username | Password |
|---|---|---|
| `CITIZEN` | `demo.citizen` | `PanoptesDemo#2026` |
| `INSPECTOR` | `demo.inspector` | `PanoptesInsp#2026` |

Demo seeding is disabled automatically when `PANOPTES_ENV=production`. Never enable `PANOPTES_SEED_DEMO_ACCOUNTS=true` in production.

### 3. Running Tests & Checks

```powershell
# Backend tests (18 tests: compliance, Case 39, auth/RBAC, file security, Alembic migrations, offline EasyOCR smoke, E2E reload persistence)
.\.venv\Scripts\python.exe -m pytest backend -v

# Frontend checks
Set-Location web
npm run lint
npx tsc --noEmit
npm run build
```

---

## Database Migrations & Seeding (PostgreSQL / Alembic)

```powershell
Set-Location backend
# Point DATABASE_URL to your Railway dev database public TCP proxy URL locally (stored in ignored backend/.env)
..\.venv\Scripts\alembic.exe upgrade head
```

- Initial revision `0001_initial_schema` creates `users`, `compliance_rules`, `compliance_thresholds`, and `inspections` with indexes.
- `seed_database()` idempotently populates the 10 PCR 2011 rules and 5 Table II font thresholds.
- Legacy SQLite `inspections.db` records are **never** migrated to Railway PostgreSQL.

---

## Deployment Configuration

### Railway (Backend API + PostgreSQL + Volume)

1. Create a Railway project with a **PostgreSQL** service (and keep development and production in separate Railway environments).
2. Add a service from this GitHub repo with **Root Directory** = `backend` (uses `backend/Dockerfile`, `backend/railway.json`, `backend/start.sh`).
3. Attach a **Railway Volume** mounted at `/app/data`.
4. Set environment variables on the Railway API service:
   - `DATABASE_URL`: Private reference `${{Postgres.DATABASE_URL}}`
   - `PANOPTES_DATA_DIR`: `/app/data`
   - `PANOPTES_MODEL_DIR`: `/app/data/models`
   - `PANOPTES_AUTH_SECRET`: Long random secret
   - `PANOPTES_CORS_ORIGINS`: Exact Vercel frontend URL (e.g. `https://panoptes.vercel.app`)
   - `PANOPTES_ENV`: `production`
   - Optional inspector bootstrap: `PANOPTES_BOOTSTRAP_INSPECTOR_USERNAME`, `PANOPTES_BOOTSTRAP_INSPECTOR_PASSWORD`
5. Minimum tested container sizing: **1 GB RAM / 1 vCPU** with `--workers 1` (measured local CPU EasyOCR working set: ~490 MB RSS, ~1.8s warm init, ~5.8s per scan).

### Vercel (Next.js Frontend)

1. Import this GitHub repo in Vercel with **Root Directory** = `web` (`web/vercel.json`).
2. Set `NEXT_PUBLIC_API_URL` to your Railway service's public `https://...` URL.
3. Do **not** expose `DATABASE_URL` or `PANOPTES_AUTH_SECRET` in `NEXT_PUBLIC_*` variables.

---

## Future scope

Not built yet, or only partly built. Grouped by reason.

**Legal and compliance**
- Legal certification or sign-off. The tool is a screening aid only.
- Full coverage of the Packaged Commodities Rules, 2011. Ten checks exist today.
- Measuring letter height from the image. The app assumes a fixed height (`2.5 mm`) when it cannot measure one.
- Scaling font height against the real pack area, not the whole image.
- Updating rules when the Rules are amended (`seed_database()` in `backend/app/db/seed.py` only inserts missing `rule_key` entries and does not update existing rows; added beyond the initial audit).

**Recognition quality**
- Front and back of a pack in one report.
- Barcode or EAN lookup as a product data source. The QR code is detected (`cv2.QRCodeDetector().detectAndDecode`), and any decoded payload is discarded rather than validated or stored.
- Image cleanup before OCR: cropping, deskew, perspective correction, and glare removal. Only downscaling (`> 1200 px`) and rotation exist now.
- 180-degree rotation check (`run_ocr_pipeline` checks 0°, 270°, and 90° only).
- Stronger OCR for poor photos, and a real OCR timeout. The `PANOPTES_OCR_TIMEOUT_SECONDS` setting exists in `backend/app/core/config.py` but is not enforced.
- Scripts beyond English, such as Tamil and Hindi (`easyocr.Reader(["en"])`).
- Tighter extraction for USP and country of origin, which can pick up nearby text.

**Product features**
- Stored OCR boxes and confidence, so saved inspections can show the full evidence viewer.
- Batch upload and server-side paging and filtering of inspection lists (`GET /api/inspections` returns all accessible records; filtering/paging runs client-side).
- Real escalation: `POST /api/complaints/dispatch` returns a reference number but does not save or send anything.
- Deleting an inspection also removes its uploaded image and PDF from `PANOPTES_DATA_DIR`.
- Password change and profile pages in Settings.

**Quality and operations**
- End-to-end browser tests in `web/`. Backend unit and API tests exist (`backend/test_*.py`).
- PDF fixes in `backend/app/services/reports.py`: the `₹` symbol renders as a box (`■`), long text is truncated, the uploaded image is not embedded, and `EXEMPT` overall verdicts fall into the red banner color branch (last detail added beyond the initial audit).
- Removing or updating the legacy Streamlit app (`app.py`, `streamlit_app.py`) and `FRONTEND/` UI, which still show old government branding and no longer authenticate against Bearer JWT routes.
- Replacing the old `backend/reports/Audit_Report_*.pdf` files, which use the pre-rebuild template.

---

## Attribution & License

Licensed under the **Apache License 2.0**. Derived from [`abhiramlabs/Metrology-`](https://github.com/abhiramlabs/Metrology-), whose original commit history is preserved on `archive/upstream-metrology` and the `upstream` remote.
