# Panoptes — Change Plan

## Goal

Incrementally improve the existing packaged-commodity label inspection application and make **Panoptes** the product identity. Preserve working OCR, image processing, deterministic compliance checks, and report generation while delivering a substantially better shadcn/ui frontend.

This is an improvement/migration of an existing codebase—not a ground-up rewrite. The user is developing on Windows 11 with PowerShell, has Python 3.12 installed, has installed the shadcn CLI/package but has not initialized a Next.js application, and will use Antigravity as the primary implementation agent. Audit the actual Panoptes repository before changing files.

## Target architecture

| Area | Direction | Deployment |
|---|---|---|
| Web app | Next.js App Router, React, TypeScript | Vercel |
| UI system | Initialize shadcn/ui inside `web/` + Tailwind CSS | Part of web app |
| API | Existing Python/FastAPI service | Railway |
| OCR/image processing | Preserve current OCR engines, OpenCV and image pipeline | Railway |
| Compliance | Preserve deterministic rule engine; add tests before changes | Railway |
| Database | Migrate the existing SQLite/SQLAlchemy data model to PostgreSQL after schema audit and a tested rollback plan | Railway PostgreSQL |
| Uploads/reports | Explicit persistent storage decision; never rely on ephemeral filesystem | Railway Volume or object storage |

The preferred shape is a monorepo with a new Next.js app in `web/` and the existing Python backend. Preserve the upstream `FRONTEND/` assets/source until their features are migrated. Do not create a lowercase `frontend/` next to `FRONTEND/` on Windows or attempt a case-only rename.

## Product and UI direction

Panoptes should look like a serious inspection workspace: clear, evidence-led, fast to understand, responsive, and visually consistent. Use shadcn/ui primitives as the foundation, but do not make every page look like an untouched component demo.

### Design principles

- A compact application shell with clear navigation and an obvious primary action.
- Excellent typography, consistent spacing, strong hierarchy, restrained colors, and one deliberate accent.
- Compliance outcomes must be readable and accessible; never use color as the only signal.
- Use tables and structured evidence panels for information-dense screens.
- Keep desktop efficient while making the scanner usable on phones.
- Provide polished loading, empty, error, retry, and success states.
- Avoid generic SaaS dashboard filler, fake charts, fake metrics, neon/3D/glass effects, gratuitous animation, and nonfunctional controls.

### Proposed routes (adapt existing routes rather than duplicating)

```text
/dashboard
/inspections/new
/inspections/[inspectionId]
/history
/reports/[reportId]
/rules
/settings
```

### Core screens

1. **Dashboard:** real inspection totals, status distribution, recent activity, and New Inspection CTA. Label fixture data as demo data if real API data is not yet available.
2. **New inspection:** drag-and-drop, file picker, camera capture where supported, allowed format/size guidance, image preview, progress, retry, and actionable errors.
3. **OCR review:** source image and extracted fields side by side; confidence/bounding boxes only if supplied by the backend; allow manual review where appropriate.
4. **Compliance result:** overall result plus rule-by-rule result, extracted evidence, reason, applicable rule/version, and next action. Keep `REVIEW REQUIRED` distinct from `FAIL`.
5. **History:** search/filter/sort and pagination only where the API supports them; include useful empty and failure states.
6. **Report:** preview and download/print, report metadata, rule breakdown, source evidence, and honest hash limitations.
7. **Rules/help/settings:** explain implemented features; link legal sources only when checked and versioned.

## Work phases and exit criteria

### Phase 0 — Panoptes repository audit (one task thread)

- Inspect branch, remotes, recent commits, repository tree, package manifests/lockfiles, Python dependencies, `components.json`, Tailwind config, deployment files, and agent instructions.
- Determine the true current entry points: Streamlit, FastAPI, static frontend, or a combination.
- Confirm that no Next.js app has been initialized yet and that only the shadcn package/CLI is installed. If the repository contains no Next.js app, T1 creates one in `web/` and initializes shadcn inside it.
- Document API routes and response shapes, database schema, upload/report locations, OCR engines, model-weight behavior, and test commands.
- Run existing tests and capture a baseline before code changes.

**Exit:** short architecture map, known risks, baseline test report, and agreed frontend directory.

### Phase 1 — Frontend foundation and design system

- If T0 confirms there is no app, create one Next.js App Router + TypeScript + Tailwind application in `web/` and initialize shadcn there. If an app is discovered, reuse it rather than creating a duplicate.
- Use npm for the new `web/` app unless T0 discovers an existing package manager/lockfile to preserve.
- Establish Panoptes design tokens: typography, colors, spacing, radii, focus rings, status colors, and responsive breakpoints.
- Build shared app shell, desktop navigation, mobile navigation, page header, breadcrumbs, and feedback components.
- Establish reusable patterns for cards, tables, forms, dialogs, badges, alerts, skeletons, and evidence panels.

**Exit:** app builds; navigation and shared components are responsive and accessible; no duplicate shadcn initialization.

### Phase 2 — Dashboard and scan flow

- Build the dashboard using actual API data or clearly marked demo fixtures.
- Implement image upload/capture with client-side validation and progress/error handling.
- Integrate the existing OCR endpoint without changing OCR behavior.
- Build OCR review that preserves the link between the uploaded image and extracted fields.

**Exit:** supported upload-to-OCR journey works locally against the existing API.

### Phase 3 — Compliance results and API integration

- Document and type actual FastAPI request/response schemas.
- Add a central typed API client, base URL configuration, and consistent error handling.
- Present rule outcomes with evidence, explanations, rule identifiers, and next actions.
- Preserve distinctions between pass, fail, exemption, and manual review.
- Add contract tests/fixtures where they protect the integration.

**Exit:** supported scan-to-result journey works end to end without fabricated results.

### Phase 4 — History, reports, and UX hardening

- Build history and report views using actual backend capabilities.
- Preserve existing report generation and download behavior.
- Improve keyboard navigation, labels, contrast, responsive behavior, error recovery, and reduced-motion support.
- Preserve working localization; do not claim translations that are incomplete.

**Exit:** primary flows have complete loading/empty/error/success states and pass a manual responsive/accessibility review.

### Phase 5 — Backend reliability and persistence

- Improve upload validation, safe filenames, timeouts, CORS configuration, and consistent API errors.
- Refactor route/service boundaries only when behavior can be preserved and tested.
- Audit the existing SQLite/SQLAlchemy schema, seed data, transaction assumptions, and file references.
- Create a versioned migration plan to Railway PostgreSQL with backup, test import, row-count/data-integrity checks, rollback, and environment separation. Do not switch application code until the migration passes.
- Use a dedicated Railway development database for local Windows development. The local app uses the Railway public TCP Proxy URL; the deployed API uses Railway's private database URL within the same project.
- Choose Railway Volume or object storage for uploads and generated reports; test restart/redeploy behavior independently from database persistence.

**Exit:** baseline and regression tests pass; persistence behavior is documented and verified.

### Phase 6 — Deployment and demo readiness

- Deploy the Python API/OCR service to Railway with the correct root directory, build/start commands, `PORT` binding, health check, environment variables, and resource monitoring.
- Deploy the web app to Vercel with its production API URL and matching CORS origin.
- Keep model downloads/cache behavior predictable; do not commit OCR weights.
- Run a deployed smoke test: upload image → OCR → compliance result → inspection/report retrieval.
- Document Railway usage/cost expectations and storage limitations.

**Exit:** one complete deployed demo works, and redeploys do not silently discard required inspection data.

## Windows laptop prerequisites and deployment assumptions

Local development is **Windows 11 + PowerShell only**. Do not require WSL/Ubuntu, Docker Desktop, CUDA, or a local PostgreSQL server.

Required:
- Git for Windows.
- Node.js 24.x (minimum Next.js requirement is 20.9) and npm.
- Python 3.12 64-bit, pip, and `venv`. The upstream README documents Python 3.10–3.13; the current PyTorch Windows documentation lists Python 3.9–3.12, so Python 3.12 is the right starting point. Verify actual EasyOCR/Torch wheels during T0/T5.
- PowerShell, Chrome/Edge, and Antigravity.
- A `web/` Next.js App Router + TypeScript + Tailwind project, created in T1 because the user has only installed the shadcn CLI/package and has not initialized Next.js. Run shadcn initialization inside `web/`.

Selected database/deployment:
- Railway PostgreSQL is the target for shared development and production, but use separate environments/databases and credentials.
- A local Windows API process connects to a dedicated Railway development DB through Railway's public TCP Proxy (`DATABASE_PUBLIC_URL`). This may incur network-egress charges.
- A FastAPI service hosted in the same Railway project should use the private `DATABASE_URL` reference instead of the public TCP proxy.
- Vercel hosts the Next.js frontend. Railway hosts FastAPI/OCR and PostgreSQL.
- Use Railway Volume or object storage for uploads/reports/model cache if needed; PostgreSQL does not make container files persistent.

Optional:
- DBeaver or pgAdmin (choose one) for inspecting Railway PostgreSQL.
- `psql` CLI for database troubleshooting.
- Docker Desktop only if a later task has a specific container-based requirement.

Hardware guidance: the HP Pavilion's 16 GB RAM and Intel Iris Xe are suitable for frontend development and CPU-based OCR testing. Do not install CUDA. Keep 15–20 GB of disk space free for dependencies, OCR weights and build caches. Run one OCR model/worker at a time during local testing.

## Explicit non-goals for the first release

- Do not rewrite OCR engines.
- Do not rewrite statutory compliance logic just to change architecture.
- Do not migrate the database until the Railway PostgreSQL schema/data migration passes tests and has a backup/rollback plan.
- Do not remove Streamlit/static frontend code until the audit proves it is obsolete and required features/assets have been preserved.
- Do not build unrequested complex roles, billing, or multi-tenant features.
- Do not present Panoptes as an official legal certification or guarantee that a package is legally compliant.

## Release acceptance checklist

- Existing OCR/compliance baseline is recorded and regression tests pass.
- A user can upload/capture a package-label image and see the original image alongside extracted declarations.
- A user can view rule-level results, evidence, explanations, and manual-review states.
- History and report actions use real backend behavior.
- UI is responsive, keyboard usable, and has loading/empty/error/success states.
- Frontend typecheck/lint/build and backend tests pass, with exceptions documented.
- Railway API and Vercel frontend work together in a deployed smoke test.
- Environment variables, storage persistence, model caching, and usage/cost constraints are documented.
