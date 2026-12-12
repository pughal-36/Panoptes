# Panoptes — Windows-Only, Thread-Oriented Task Cards

Use **one task card per Antigravity conversation thread**. This is the execution queue; do not paste the whole planning pack into every thread.

## Thread protocol

Give each thread only:
1. `AGENTS.md`.
2. Its task card below.
3. The previous task's handoff (maximum 12 bullets), if needed.

Rules: run local commands in PowerShell; inspect only relevant files; do not restate the full plan; do not edit another task's owned files; do not push/force-push unless T0 documents the approved Git plan. Antigravity is the primary implementation agent. Keep only one thread actively editing the working tree at a time.

## Task order

| ID | Thread | Depends on | Ownership |
|---|---|---|---|
| T0 | Repository, remotes, Git provenance and baseline audit | — | Read-only audit |
| T1 | Windows frontend foundation and shadcn initialization | T0 | `web/`, design tokens, shared UI |
| T2 | App shell and dashboard | T1 | App shell/dashboard |
| T3 | Scanner and OCR review | T1, T0 API contract | Scanner/OCR UI |
| T4 | Compliance results, history and reports | T1, T0 API contract | Results/history/reports UI |
| T5 | Railway PostgreSQL schema and data migration | T0 | DB schema, migrations, import scripts |
| T6 | FastAPI hardening and PostgreSQL integration | T0, T5 | Python backend only |
| T7 | Frontend-backend integration and QA | T2–T6 | API client/integration fixes |
| T8 | Railway and Vercel deployment | T7 | Deployment config/docs |
| T9 | Release audit and documentation | T8 | README/release checklist |

Do not start T2–T4 until T1 establishes shared UI conventions. T3 and T4 may run in parallel only if Antigravity is not editing the shared working tree from both threads at once; prefer sequential work to avoid conflicts. T5/T6 are sequential. T7/T8/T9 are sequential.

---

## T0 — Repository, Git provenance and baseline audit (read-only)

**Prompt:**

> Read `AGENTS.md` and only the relevant sections of `CHANGE_PLAN.md`, `COMMIT_PLAN.md`, and this task card. Audit the local Panoptes checkout using Windows PowerShell only. Inspect `git status`, `git log --all`, remotes, branch names, whether the user's Panoptes remote is empty or initialized, repository tree, upstream license/attribution, README, root and backend requirements, Streamlit/FastAPI/static frontend entry points, API routes/schemas, SQLite schema, upload/report/model paths, Vercel/Railway config, and tests. Confirm Python 3.12 works with the actual OCR dependencies; do not install or upgrade packages unless needed to run a baseline test. Confirm that only the shadcn package/CLI is installed and no Next.js app exists. Do not modify application files, rewrite Git history, change remotes, push, or force-push. Return under 40 lines: architecture map, actual entry points, dependency/test baseline, Next.js/shadcn status, database migration risks, proposed Git import strategy, and exact next task.

**Done when:** the repository and Git provenance are understood, tests have a baseline, and the safe import/push plan is documented.

## T1 — Windows frontend foundation and shadcn initialization

**Prompt:**

> Read `AGENTS.md` and the T0 handoff. Work in Windows PowerShell. Since the user has only installed the shadcn CLI/package and has not initialized Next.js, create one Next.js App Router + TypeScript + Tailwind application in `web/` if T0 confirms no existing app. Initialize shadcn inside `web/`, verify `components.json` and `components/ui/`, and keep one npm lockfile for this app. Reuse any existing valid app if T0 unexpectedly finds one. Establish Panoptes design tokens, typography, accessible status colors, responsive foundations, and shared UI conventions only. Do not build dashboard/scanner pages yet. Run `npm run build` and lint/typecheck scripts that exist. Return a concise handoff to T2.

**Done when:** the Next.js app runs on Windows, shadcn is configured in the correct folder, and the design foundation builds.

## T2 — Application shell and dashboard

**Prompt:**

> Read `AGENTS.md` and the T1 handoff. Build Panoptes's responsive application shell: desktop sidebar, mobile navigation, page header, breadcrumbs, and consistent content layout. Build the dashboard using verified API data; if endpoints are unavailable, use clearly labelled demo fixtures isolated from production data. No fake metrics. Own only app-shell and dashboard feature files. Run focused frontend checks and hand off to T3/T4.

**Done when:** navigation works at desktop/mobile widths and dashboard values are honest.

## T3 — Scanner and OCR review

**Prompt:**

> Read `AGENTS.md`, T0's API contract notes, and T1/T2 handoff. Build the new-inspection upload flow and OCR review UI using the existing FastAPI contract. Include drag/drop, file picker, camera capture where supported, image preview, size/type validation, progress, retry, and actionable errors. Display extracted fields beside the original image. Do not invent confidence values or bounding boxes. Do not change OCR logic. Own only scanner/OCR frontend files. Run focused checks and hand off.

**Done when:** a supported image can be submitted and the actual OCR response can be reviewed.

## T4 — Compliance results, history and reports

**Prompt:**

> Read `AGENTS.md`, T0's API contract notes, and T1/T2 handoff. Build rule-by-rule results, inspection history, and report views using existing API capabilities. Show evidence, reason, legal rule reference/version, and next action only where supported by verified data. Keep PASS, FAIL, REVIEW REQUIRED, and EXEMPT distinct. Do not fabricate history or claim legal certification. Own only result/history/report frontend files. Run focused checks and hand off.

**Done when:** a user can inspect a real result, find prior inspections, and access an existing report.

## T5 — Railway PostgreSQL schema and data migration

**Prompt:**

> Read `AGENTS.md` and the T0 handoff. Work only on the database layer. Audit the current SQLite/SQLAlchemy schema and application queries, then design the Railway PostgreSQL schema migration. Add versioned migrations (use Alembic if appropriate), safe configuration for `DATABASE_URL`, a repeatable import/seed process, and a rollback/backup procedure. Use a dedicated Railway development DB, not production. For local Windows connections use the Railway `DATABASE_PUBLIC_URL` from an ignored `.env`; for Railway-hosted services use the private database URL reference. Do not expose or print secrets. Do not delete the SQLite source database. Test schema creation and data integrity (row counts, key relationships, dates, and representative queries) before switching application defaults. Return exact migration/rollback instructions and next task.

**Done when:** PostgreSQL schema and test data migration pass against the dev DB, with SQLite retained as a rollback source.

## T6 — FastAPI hardening and PostgreSQL integration

**Prompt:**

> Read `AGENTS.md`, the T0 API contract and T5 handoff. Work only in the Python backend. Preserve OCR/compliance behavior. Add regression tests first, then make justified changes to PostgreSQL integration, upload validation, safe filenames, CORS allowlist, timeouts, API errors, and route/service boundaries. Do not replace OCR engines or change response contracts without documenting compatibility. Run the relevant backend test suite against an isolated test database. Return exact test results and API contract changes for T7.

**Done when:** backend changes are tested and the frontend-facing API contract is stable.

## T7 — Frontend-backend integration and QA

**Prompt:**

> Read `AGENTS.md` and the T2–T6 handoffs. Integrate the frontend with FastAPI using one typed API client, centralized base URL, and consistent error handling. Test upload → OCR → compliance result → history/report against the Railway development database. Verify loading, empty, error, retry, and success states, plus responsive and keyboard behavior. Do not broaden scope. Run frontend build/typecheck/lint and backend regression tests; return pass/fail and deployment prerequisites for T8.

**Done when:** the complete local Windows workflow works against the actual backend and isolated Railway development database.

## T8 — Railway and Vercel deployment

**Prompt:**

> Read `AGENTS.md` and the T7 handoff. Configure FastAPI/OCR on Railway and Next.js on Vercel. Verify monorepo root directories, build/start commands, Railway `PORT` binding and `0.0.0.0` host, health check, environment variables, CORS origins, model cache, and persistent storage for uploads/reports. Railway-hosted API must use the database's private URL; do not use the public TCP proxy for same-project service traffic. Keep development and production databases separate. Do not expose secrets or commit `.env`. Deploy and smoke-test the complete workflow. Report actual resource use, storage behavior, and costs/limitations; do not claim unverified persistence.

**Done when:** deployed frontend and backend complete a real inspection flow and database/file persistence is verified.

## T9 — Release audit and documentation

**Prompt:**

> Read `AGENTS.md` and the T8 handoff. Perform a release audit only: verify Windows setup instructions, dependencies, environment variables, tests, build commands, Railway/Vercel configuration, PostgreSQL backup/restore, file persistence, OCR/legal limitations, attribution/license, and demo steps. Update README and release checklist. Do not introduce new features or broad refactors. Return a short release summary, known limitations, checks performed, and exact final push steps for the approved Git history strategy.

**Done when:** another developer can clone Panoptes, run it on Windows, understand limitations, and reproduce deployment.

---

## Required handoff format (every thread)

```text
Task: T# — <name>
Status: done | blocked | partial
Changed files: <short list>
Key decisions: <up to 3 bullets>
Checks run: <commands and pass/fail>
Not run / blockers: <short note>
Next task: T# — <name>
```

Keep the handoff under 12 bullets. Include results, not reasoning transcripts. Do not repeat the entire project plan in subsequent threads.
