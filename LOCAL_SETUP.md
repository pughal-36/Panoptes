# Panoptes — Windows-Only Local Setup

## Confirmed project decisions

- Product/repository: **Panoptes**.
- Local development OS: **Windows 11 only**. Use PowerShell; do not move development into WSL, Ubuntu, or a Linux shell.
- Laptop: HP Pavilion, 12th Gen Intel Core i5-1235U, 16 GB RAM, Intel Iris Xe.
- Python: **3.12 64-bit is already installed**.
- Primary coding agent: **Antigravity**.
- Frontend deployment: Vercel.
- API and PostgreSQL: Railway.
- Database direction: Railway PostgreSQL, with separate development and production environments.

Railway's hosted runtime may use Linux internally. That does not change the user's Windows-only local development requirement.

## Required local software

| Tool | Required state | Purpose |
|---|---|---|
| Windows 11 | Already available | Local OS |
| PowerShell | Windows PowerShell 5.1 or PowerShell 7 | All local commands |
| Git for Windows | Installed; verify version | Source control |
| Node.js | 20.9+; Node 24.x preferred | Next.js frontend |
| npm | Bundled with Node.js | Frontend package manager unless audit finds an existing lockfile |
| Python | 3.12 64-bit | FastAPI and OCR |
| pip + venv | Available through Python | Isolated Python dependencies |
| Chrome or Edge | Current | UI, camera, and responsive testing |
| Antigravity | Primary coding agent | Bounded implementation tasks |

Do not install WSL, Ubuntu, Docker Desktop, CUDA, a local PostgreSQL server, or extra OCR engines for the initial setup. Add a tool only when a specific task demonstrates that it is needed.

## Optional Windows tools

- **DBeaver Community or pgAdmin:** GUI client to inspect the Railway development PostgreSQL database.
- **PostgreSQL command-line tools (`psql`):** optional; useful for database diagnostics, not required to start.
- **PowerShell 7:** optional; Windows PowerShell 5.1 is sufficient for the commands in this guide.

Do not install both DBeaver and pgAdmin unless you have a reason. One database GUI is enough.

## Verify the Windows toolchain

Open **PowerShell**, not Ubuntu/WSL, and run:

```powershell
git --version
node --version
npm --version
py -3.12 --version
py -3.12 -m pip --version
py -0p
```

Next.js currently requires Node.js 20.9 or newer, and its official installation guide supports Windows. Python 3.12 is within the currently documented Windows support range for PyTorch, which is a key EasyOCR dependency. Still, verify the exact dependency resolution against the repository's requirements before installing everything. See the official Next.js and PyTorch documentation linked below.

## Clone the source into the Panoptes working folder

The source repository is `https://github.com/abhiramlabs/Metrology-`. The destination remote is the user's newly created Panoptes repository. Do not push to the upstream repository.

If you have **not cloned the source yet**, use a PowerShell session:

```powershell
New-Item -ItemType Directory -Force D:\Projects | Out-Null
Set-Location D:\Projects

git clone https://github.com/abhiramlabs/Metrology-.git Panoptes
Set-Location .\Panoptes

# Keep the original repository as a read-only source remote.
git remote rename origin upstream

# Replace the placeholder with your own Panoptes GitHub URL.
git remote add origin https://github.com/<GITHUB_USERNAME>/Panoptes.git

git remote -v
git status --short --branch
git log --oneline --decorate --all -20
```

If the source is already cloned locally, do not clone it a second time. Open that working folder and inspect `git remote -v` first. Rename/add remotes only after checking the existing names.

**Important:** if the Panoptes GitHub repository was initialized with its own README, license, or `.gitignore`, its remote may already contain a separate commit. Do not force-push or merge blindly. T0 must inspect this and choose the safe import path.

## Git history and attribution policy

The upstream GitHub page currently shows six commits and identifies the project license as Apache-2.0. Preserve the upstream license and any copyright/attribution notices present in the source tree.

Recommended approach:

1. Keep the original remote named `upstream`.
2. Keep a local archive branch such as `archive/upstream-metrology` pointing to the original history.
3. Create Panoptes's `main` history from one clearly labelled, source-attributed baseline import commit, then create new Panoptes commits using the proposed Conventional Commit messages in `COMMIT_PLAN.md`.
4. Do not edit original authors' names, emails, timestamps, or commit messages to imply that they authored Panoptes work.
5. Decide with T0 whether the archive branch should also be pushed to the Panoptes remote. Do not rewrite or force-push any remote history until this plan is checked and the user explicitly approves it.

This produces a clean Panoptes main timeline while preserving the source project's provenance. If the user still requests rewording all inherited commit messages, explain the history rewrite and force-push consequences first; do not do it automatically.

## Python environment on Windows

Run these commands from the Panoptes repository root after T0 confirms the active backend requirements file:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell blocks activation, use a process-scoped policy only for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Then install only the requirements file confirmed by T0. For example, if `backend\requirements.txt` is the active file:

```powershell
python -m pip install -r backend\requirements.txt
```

Do not install root and backend requirements blindly. The upstream root requirements currently list EasyOCR, Torch, TorchVision, OpenCV-headless, NumPy `<2`, FastAPI, SQLAlchemy, and ReportLab. Confirm whether a separate backend requirements file differs before choosing one. The README also describes PaddleOCR, so T0 must check whether it is actually installed/imported or merely documented.

If a Torch wheel fails to install on Python 3.12, do not randomly downgrade packages. Capture the full error and check the official PyTorch Windows CPU installation selector first. The Pavilion uses Intel integrated graphics; use CPU wheels and do not install CUDA.

## Frontend foundation — only after T0 confirms there is no Next.js app

The user has installed the shadcn package/CLI, but has **not initialized a Next.js project**. Installing the shadcn CLI alone does not create a React app or a configured component system.

The proposed frontend directory is `web\`. The upstream already contains an uppercase `FRONTEND\` directory; Windows is case-insensitive, so do not create a lowercase `frontend\` beside it and do not rename it by case only.

After T0 confirms there is no existing Next.js app and T1 is approved, run from the Panoptes root:

```powershell
npx create-next-app@latest web --yes
Set-Location .\web
npx shadcn@latest init
npm run dev
```

Use the prompts/defaults to configure TypeScript, Tailwind CSS, App Router, and the `@/*` import alias. The shadcn initialization must run inside `web\`, not at the Panoptes root. Verify that `components.json` and `components\ui\` are created. Do not run this if T0 finds an existing Next.js app that should be reused.

Keep the generated `package-lock.json` and use npm consistently for this new app unless T0 finds a repository-level package-manager decision. Do not create `pnpm-lock.yaml`, `yarn.lock`, or a second lockfile.

## Railway PostgreSQL — shared development database

The user's chosen database is Railway PostgreSQL. Use separate Railway environments or separate database services for development and production; never point local development or tests at production data.

Railway PostgreSQL is private by default. To let the Windows laptop connect to the development database, the Railway database service must have **Settings → Networking → Public Access** configured. Railway creates a TCP Proxy and provides a `DATABASE_PUBLIC_URL` connection string. Railway documents that TCP Proxy traffic can incur network-egress charges.

Recommended connection pattern:

- **Local Windows development:** use the development database's `DATABASE_PUBLIC_URL`, stored only in the backend's ignored local `.env` file. Use the TLS settings supported by the generated connection string/driver.
- **Backend deployed on Railway:** use the private `DATABASE_URL` service reference from the same Railway project/environment. Do not route Railway-to-Railway traffic through the public TCP Proxy.
- **Production:** separate database/environment and credentials from development.
- **Tests:** use test fixtures and an isolated test database/schema; never run destructive tests against the shared dev database unless the test explicitly creates and cleans up its own isolated data.

Never paste a database URL/password into Antigravity prompts, Git commits, screenshots, or chat. Use environment variables and `.env.example` placeholders. Do not expose the production database publicly just to make local development convenient. Review Railway usage and network-egress charges.

Railway's PostgreSQL service is a managed single-node deployment by default. Configure backups/point-in-time recovery as appropriate before storing important production data. Do not assume that a Railway database automatically solves backup, failover, or application-file storage requirements.

## Uploads, OCR models, and generated reports

- Keep model weights and cache files outside Git.
- Keep user-uploaded images and generated PDFs out of Git.
- Do not assume the Railway container filesystem persists across deploys. The deployment task must select and test a Railway Volume or external object storage for uploads/reports/model cache if needed.
- Store inspection metadata and relational records in PostgreSQL; do not put large image binaries into database rows without a documented reason.

## Local run commands

Only run commands after T0 confirms the actual module names and requirement locations.

Example FastAPI command from the repository root if `backend\main.py` is the active API entry point:

```powershell
Set-Location .\backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Example frontend command in a second PowerShell window:

```powershell
Set-Location D:\Projects\Panoptes\web
npm run dev
```

Do not assume the original Streamlit entry point, FastAPI server, and static frontend are interchangeable. T0 must identify which application is active and which features need to be carried forward.

## Resource guidance for the HP Pavilion

- 16 GB RAM is workable for Next.js development and CPU-based OCR, but run one OCR model/worker at a time during local testing.
- Keep roughly 15–20 GB of free disk space available as a practical buffer for Node modules, Python wheels, OCR model weights, and build caches.
- Do not install CUDA for Intel Iris Xe.
- Avoid simultaneous `npm install`/`pip install` runs while the machine is under load.
- Close unused development servers and large browser tabs during OCR tests.

## Railway and Vercel accounts

Create the Railway account and connect GitHub now if desired, but do not deploy the backend or create production resources until T7/T8 verifies service settings. Create a Railway development project/environment and development database when T5 needs it. Review plan/usage limits before leaving services running.

Vercel is not required for local development. Connect the Panoptes GitHub repository when the Next.js app is ready for deployment. Configure the production API base URL only after Railway's backend domain and CORS allowlist are known.

## Before starting Antigravity

- Put `AGENTS.md`, `CHANGE_PLAN.md`, `COMMIT_PLAN.md`, `TASKS.md`, and this file in the Panoptes repository root.
- Start with **T0** in `TASKS.md`; it is read-only and uses PowerShell commands.
- Give Antigravity one task card per thread, plus only the previous handoff (maximum 12 bullets).
- Keep only one Antigravity thread actively editing this repository at a time unless file ownership is explicitly separated.
- Do not push or force-push until the repository/remote/history plan has been reviewed.
