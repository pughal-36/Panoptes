# AGENTS.md — Panoptes

## Product identity and mission

- **Product/repository name:** Panoptes.
- **Product description:** a packaged-commodity label inspection tool that extracts label declarations and checks them against configured Legal Metrology requirements.
- **Source project:** the starting code may come from `abhiramlabs/Metrology-`. Treat that only as source-code provenance. Do not call the rebuilt product or repository “Metrology”; use **Panoptes** in new UI copy, documentation, package metadata, environment examples, and commit subjects unless describing the upstream source.
- **Strategy:** incrementally improve the existing application. This is not a ground-up rewrite.

## Local development constraint

- Develop locally on the user's HP Pavilion in **Windows 11 only**.
- Use PowerShell and Windows-native Python/Node/Git. Do not ask the user to move into WSL, Ubuntu, Bash, or a Linux development environment.
- Railway/Vercel hosted runtimes may be Linux; that is cloud deployment, not local development.
- Do not require Docker Desktop or a local PostgreSQL server for the initial workflow. The selected shared development database is Railway PostgreSQL.

Priorities:
1. Preserve and test existing OCR, image processing, compliance rules, and report generation.
2. Build a substantially better, responsive, professional frontend using the repository's existing Next.js/React and shadcn/ui setup where present.
3. Connect the frontend to verified FastAPI contracts.
4. Make local development and Railway deployment reproducible.
5. Be precise about OCR uncertainty and legal limitations. Panoptes is a screening/decision-support tool, not a government certification system.

## Mandatory repository discovery

The user's new repository is **Panoptes**. Do not assume it is identical to the upstream repository or to a prior local clone.

At the start of the audit task, inspect from **PowerShell on Windows**:

```powershell
git status --short --branch
git log --oneline --decorate --all -20
git remote -v
Get-ChildItem -Force
Get-ChildItem -Recurse -File -Force | Where-Object {
  $_.FullName -notmatch '\\(\.git|node_modules|\.venv|__pycache__|models|uploads|reports)\\'
} | Select-Object -ExpandProperty FullName
```

Do not use WSL, Ubuntu, Bash, or Linux filesystem paths for local development. All local setup commands and scripts must be Windows/PowerShell compatible.

Also inspect the root README, package manifests and lockfiles, `components.json`, Tailwind/CSS configuration, Python requirements, Docker files, deployment manifests, `.gitignore`, database schema, and current test commands.

The current upstream GitHub page shows six commits, Apache-2.0 repository metadata, root Streamlit entry points, `backend/`, `FRONTEND/`, `models/`, and `presets/`. Its README describes a FastAPI backend plus a vanilla HTML/CSS/JS frontend, and the root requirements include Streamlit, FastAPI, EasyOCR, Torch, OpenCV-headless, NumPy `<2`, SQLAlchemy, and ReportLab. The README also describes PaddleOCR, so verify whether it is actually installed and invoked. Treat all of these as audit leads, not proof that every entry point is active. Preserve upstream license/copyright notices and verify the exact checked-out tree.

Do not rewrite or fabricate inherited Git history. Use the local `git log` as the source of truth. `COMMIT_PLAN.md` lists proposed future commits only.

### Git import, provenance, and push policy

- The new remote is the user's Panoptes repository; the original repository is `upstream` and must never receive Panoptes pushes.
- Inspect `git remote -v`, `git status`, `git log`, and whether the Panoptes GitHub remote is empty before changing remotes or branches.
- Recommended history strategy: preserve the original history on a local `archive/upstream-metrology` branch and `upstream` remote; create Panoptes `main` from one clearly attributed baseline import commit; make all subsequent Panoptes work as new Conventional Commits.
- Do not rewrite original authors' names, emails, timestamps, or messages to imply they authored Panoptes work. Preserve the upstream license and notices.
- Do not push, force-push, delete branches, or rewrite history until T0 documents the exact plan and the user approves it. If a clean import is chosen, explain which branch will be pushed and whether the archive branch remains local or is also pushed.

## Architecture direction

Preferred deployment split, subject to the audit:

- **Web:** Next.js App Router, React, TypeScript, Tailwind CSS, shadcn/ui. Deploy to Vercel.
- **API/OCR:** preserve the existing Python/FastAPI service and OCR/compliance code. Deploy as a Railway service.
- **Database:** target Railway PostgreSQL as the shared development and production database, but use separate environments/databases and credentials. First audit the existing SQLite schema and SQLAlchemy models, then create and test a reversible migration/data-import plan before switching application code.
- **Local database access:** local Windows backend development may connect to a dedicated Railway development database through Railway's public TCP Proxy URL. A backend service deployed in the same Railway project must use the private `DATABASE_URL` reference. Keep secrets in ignored environment files.
- **Files:** uploads, OCR artifacts, and generated reports must not be assumed to persist on an ephemeral container filesystem. Decide on a Railway volume or object storage and test redeploy/restart behavior before production use.

Do not run OCR inside Vercel Functions. OCR and long-running image processing belong in the Python service.

### Frontend directory and shadcn rules

- The user has installed the shadcn package/CLI but has not initialized a Next.js application. T0 must confirm the repository state; do not assume shadcn is configured just because the CLI package exists.
- If no Next.js app exists, T1 should create a single Next.js App Router + TypeScript + Tailwind app in `web/`, then run shadcn initialization inside `web/` and verify `components.json` and `components/ui/`.
- Reuse an existing package manager/lockfile if T0 discovers an initialized app. For a new `web/` app, use npm (bundled with Node) unless the user explicitly changes this choice. Never create a second lockfile in the same app.
- The upstream has used an uppercase `FRONTEND/` directory. On Windows, do not create a separate lowercase `frontend/` directory or attempt a case-only rename. Prefer `web/` for a new app.
- Do not upgrade Next.js, React, Tailwind, or shadcn packages blindly. Inspect versions and follow the compatibility path for the existing app.

## Frontend quality bar

The frontend is a major deliverable. It should feel like a precise, trustworthy inspection workspace—not a generic admin template and not a flashy hackathon landing page.

### Visual direction

- Strong typography hierarchy, deliberate spacing, consistent design tokens, and restrained neutral surfaces with one clear accent.
- Accessible contrast and status treatments; do not communicate a result through color alone.
- Responsive desktop, tablet, and phone layouts.
- Use shadcn/ui components as editable source and compose them into reusable Panoptes components.
- Use Lucide icons consistently.
- Use motion only when it improves feedback; respect reduced-motion preferences.
- Avoid gratuitous gradients, glassmorphism, neon/cyber styling, oversized hero sections, random 3D effects, emoji icons, excessive pills, and meaningless charts.
- Prefer evidence-first layouts: show the detected declaration, source evidence, result, reason, and next action together.

### User journeys to support where the API allows

1. **Dashboard:** real inspection counts/statuses, recent activity, and a clear “New inspection” action. Never invent metrics.
2. **New inspection:** drag/drop, file picker, camera capture where supported, format/size validation, progress, retry, and clear failure feedback.
3. **OCR review:** original image beside extracted declarations; show confidence or bounding boxes only when returned by the API.
4. **Compliance results:** distinct `PASS`, `FAIL`, `REVIEW REQUIRED`, and `EXEMPT` outcomes where supported. Each rule should expose evidence, reason, rule reference/version, and required action.
5. **History:** search/filter/sort/pagination only to the extent supported by actual API contracts.
6. **Reports:** preview, print/download, inspection metadata, and honest explanation of hashes/evidence provenance.
7. **Help/settings/rules:** only show capabilities and legal information that are actually implemented or sourced from authoritative material.

Every visible control must work. Include loading, empty, error, success, and retry states. Use semantic HTML, keyboard navigation, visible focus, labelled controls, and accessible dialogs. Never show a success state before the API confirms success.

## Backend, OCR, and legal safeguards

- OCR extracts text; OCR output is not itself a legal verdict.
- Keep deterministic compliance decisions separate from OCR/model output.
- Preserve current rule behavior until baseline and regression tests establish a safe change.
- Do not replace EasyOCR/PaddleOCR, OpenCV, ReportLab, or the compliance engine merely to modernize the stack. A replacement needs a measured reason and parity tests.
- Treat missing or ambiguous OCR as uncertainty/manual review rather than silently passing it.
- Validate file size, extension, MIME type, and decoded content. Do not trust client filenames or MIME headers. Generate safe filenames and prevent path traversal.
- Keep API response shapes stable unless a documented compatibility change is required.
- Configure CORS for explicit environments; do not use wildcard origins with credentials.
- Do not log raw label images, personal data, access tokens, or secrets.
- Do not claim government approval, legal certification, guaranteed compliance, or court admissibility without independent authority.

## Git, security, and dependency rules

- Work on feature branches; do not work directly on `main`.
- Never delete old app entry points, assets, model weights, presets, databases, uploads, or reports until their use and data ownership are understood.
- Back up before any destructive database change. Never reset or replace a database casually.
- Keep each commit to one logical change. Use Conventional Commits. Do not create empty commits or commits merely to inflate history.
- Never commit `.env`, credentials, API keys, model weights, user-uploaded images, generated reports, database files, `.venv`, `node_modules`, or build output.
- Maintain `.env.example` with variable names and safe placeholders only.
- Pin or constrain dependencies intentionally and retain one lockfile per package manager.
- Report exactly which commands/tests passed, failed, or were not run. Do not claim untested work is complete.

## Token-efficient, thread-oriented workflow

**Use Antigravity as the primary implementation agent and one bounded task per conversation thread.** `TASKS.md` contains the task cards and order. Keep only one thread actively editing the shared working tree at a time; parallel review-only threads are acceptable.

For every task thread:

1. Read this file and only the relevant phase/task in `CHANGE_PLAN.md` and `TASKS.md`.
2. Inspect only the files needed for that task. Do not repeatedly dump the entire repository tree or README unless doing the initial audit.
3. Do not restate the full project plan in every response. Refer to the named plan/task.
4. Do not start unrelated refactors, speculative features, or dependency upgrades.
5. Do not touch files owned by another active task. If ownership overlaps, stop and request a handoff instead of editing concurrently.
6. Make the smallest complete change, run focused checks, and create the proposed commit only after the change passes review.
7. End with a compact handoff (maximum 12 bullets): task completed, files changed, key decisions, commands/tests and results, known issue, exact next task.

For a new thread, provide the matching task card plus the previous handoff only. Do not paste the entire chat transcript. If an agent needs more context, ask it to inspect the specific source file or API schema rather than requesting a broad repository dump.

### Parallel work rules

- The repository audit and baseline must finish first.
- UI work may be split into non-overlapping feature folders only after the app shell, shared tokens, and component conventions are agreed.
- Assign clear file/folder ownership to each parallel agent.
- Keep backend contract work separate from frontend feature work until the API schema is documented.
- Integration and deployment are sequential final tasks, not parallel speculative work.

## Definition of done

A task is done only when:

- The requested behavior is implemented, not just represented by static mock UI.
- Loading/empty/error/success behavior is addressed where relevant.
- Relevant lint, typecheck, build, unit, integration, or smoke tests have run.
- Existing OCR/compliance regression tests still pass, or failures are explicitly documented and understood.
- No secrets or generated user data are included in the commit.
- The commit message describes the actual work.
- The handoff is concise and identifies the next task.
