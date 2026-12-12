# Panoptes — Proposed Commit Plan

These are proposed **Panoptes commits**, not historical commits. Create each only when the actual change is complete and its focused checks pass. Skip items already implemented. Never create empty or cosmetic commits to pad the timeline.

## Source import and Git history policy

The upstream GitHub repository currently shows six commits and Apache-2.0 metadata. Preserve its license/copyright notices. Recommended Git strategy: retain the original commit graph on an `archive/upstream-metrology` branch and `upstream` remote, and build Panoptes `main` from a single source-attributed baseline import commit. Subsequent commits should describe actual Panoptes changes. Do not reword original developers' commits to imply Panoptes authorship. T0 must inspect the actual local history/remotes and confirm the exact import/push process before any history rewrite or push.

## Proposed commits

| # | Proposed commit | Scope |
|---:|---|---|
| 1 | `chore: import upstream Metrology baseline with attribution` | Source snapshot, required upstream license/attribution notices, and explicit baseline note; only if the approved clean-history import is used. |
| 2 | `docs: add Panoptes project guide and Windows agent workflow` | Add AGENTS.md, CHANGE_PLAN.md, COMMIT_PLAN.md, TASKS.md, and LOCAL_SETUP.md. |
| 3 | `test(api): capture existing OCR and compliance baseline` | Record existing test commands/results before refactoring. |
| 4 | `build(web): scaffold Next.js App Router application` | Create `web/` only after T0 confirms no Next.js app exists. |
| 5 | `chore(web): initialize shadcn component system` | Configure shadcn/ui and verify aliases/components. |
| 6 | `style(web): establish Panoptes design tokens` | Typography, palette, spacing, radii, focus and status tokens. |
| 7 | `feat(web): build responsive application shell` | Sidebar, mobile navigation, headers, breadcrumbs and feedback patterns. |
| 8 | `feat(web): build inspection dashboard` | Real-data dashboard and primary new-inspection action. |
| 9 | `feat(web): add package image upload workflow` | File picker, drag/drop, camera support, validation, progress and errors. |
| 10 | `feat(web): add OCR review workspace` | Source image and extracted declarations; only API-provided confidence/evidence. |
| 11 | `feat(web): add evidence-based compliance results` | Rule-level outcomes, evidence, explanations, references and next actions. |
| 12 | `feat(web): add inspection history` | Search/filter and navigation backed by real API capabilities. |
| 13 | `feat(web): add inspection report viewer` | Report preview and download/print integration. |
| 14 | `build(db): add Railway PostgreSQL schema migrations` | Versioned schema migrations, environment config, backup and rollback. |
| 15 | `feat(db): migrate inspection data to PostgreSQL` | Repeatable SQLite-to-PostgreSQL import and integrity checks. |
| 16 | `refactor(api): integrate FastAPI with PostgreSQL` | Database connection/session lifecycle and compatible query layer. |
| 17 | `fix(api): harden image upload and CORS validation` | Validate decoded content, size, safe filenames, origins and errors. |
| 18 | `test(compliance): expand OCR and rule regression coverage` | Rule boundaries, ambiguous OCR, manual review and reports. |
| 19 | `refactor(storage): configure persistent inspection files` | Railway Volume/object storage paths and restart/redeploy tests. |
| 20 | `build(railway): configure Panoptes API deployment` | Backend start command, injected PORT, health check, env and private DB. |
| 21 | `build(vercel): configure Panoptes web deployment` | Frontend build, production API URL and CORS integration. |
| 22 | `test(e2e): verify package inspection workflow` | Upload → OCR → compliance → history/report end-to-end. |
| 23 | `docs: document Panoptes Windows setup and deployment` | Windows setup, env vars, migration, deployment, demo and known limitations. |

## Conventional Commit format

```text
<type>(<scope>): <imperative summary>
```

Use `feat`, `fix`, `refactor`, `test`, `docs`, `style`, `chore`, or `build`. Keep each commit one logical unit. Avoid `update`, `changes`, `final`, `misc fixes`, or `improve UI`.

## Before any commit or push

Run in PowerShell:

```powershell
git status --short --branch
git log --oneline --decorate --all -20
git remote -v
```

Never push to `upstream`. Do not force-push or rewrite the original history. Push to the Panoptes `origin` only after T0 has approved the branch/history strategy and the user is ready to publish. If the Panoptes remote was initialized with its own commit, resolve that safely before the first push; do not use `--force` as a shortcut.
