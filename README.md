# STHIRA AI · Know Before You Own
Round 1 only. Windows Git Bash, Python 3.12 and Node 24 recommended. Start in the folder containing this README. Use a fresh folder. Never commit credentials or personal documents.

## Chethan · first push to an empty repo
Replace YOUR_HANDLE. If you already cloned a populated repository, do not reinitialize or force push.
```bash
git init -b main
git add .
git status --short
git commit -m "Start STHIRA AI with React and FastAPI connectivity checks"
git remote add origin https://github.com/YOUR_HANDLE/STHIRA-AI.git
git push -u origin main
git switch -c chethan-backend
git push -u origin HEAD
```
Send the repository URL to everyone. Only Chethan merges to main. Keep main as the deployment branch.

## Chethan and Priya · each on their own machine
```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```
If Windows only recognizes py, use py -3.12 -m venv .venv. On macOS/Linux use python3 and source .venv/bin/activate. Edit backend/.env privately in VS Code. Never send its contents or screenshots.

### Chethan
Create a fresh Supabase project. Save the database password privately. Run database/001_probe.sql once in SQL Editor. This only exposes a read-only test row containing 1. Copy the project URL and publishable key into SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY. Leave GEMINI_API_KEY empty. Run from backend with the environment active.
```bash
python check_cloud.py db
python -m uvicorn app.main:app --reload --port 8000
```
Expect PASS Supabase read and http://localhost:8000/api/v1/health showing status ok. Swagger lives at /docs. Keep this terminal running. Record whether custom SMTP is ready. No auth tables or real records yet.

### Priya
Create a Gemini API key in Google AI Studio for your development account. Set only GEMINI_API_KEY locally. Run from backend.
```bash
python check_cloud.py ai
```
Report the listed generation and embedding model names or HTTP status. This checks model discovery only. No personal data or paid generation needed. Chethan will use a separate deployment key later.

## Balu
From repository root with Node 24 installed
```bash
cd frontend
npm ci
npm run build
npm run dev -- --port 5173 --strictPort
```
Open http://localhost:5173. The server on Chethan's laptop is not your localhost. Until Render is ready, API unreachable is expected unless you also run FastAPI locally. Once ready, set VITE_API_URL in frontend/.env to the Render HTTPS origin without /api/v1 and restart Vite. Click Test again. No private keys in Vite.

## Pooja
Open docs/SOURCES.md and complete the first two entries with today's observations. Use official public pages only. Commit only that file with the commands below from the root.
```bash
git add docs/SOURCES.md
git commit -m "Record official source access findings"
git push
```

## Deployment · Chethan owns both projects
1. Render web service from main. Root backend, Python runtime, build command pip install -r requirements.txt and start command python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT. Health check /api/v1/health. Pick a no-cost option if available. Confirm the HTTPS health URL responds and send the base URL to Balu.
2. Import main into Vercel. Root frontend, Vite preset, build npm run build, output dist. Set VITE_API_URL to the Render HTTPS origin before deploying.
3. Set FRONTEND_ORIGINS on Render to http://localhost:5173,https://YOUR-PRODUCTION-DOMAIN replacing the second value with the exact Vercel origin. Wait for restart. Open the Vercel URL on a phone, retry after server startup and confirm API connected. Redeploy Vercel after changing any VITE_ variable.
4. A cloud delay is a pending check. Continue independent local checks. Do not enable paid plans automatically.

## Team workflow
From the parent directory, teammates clone once with git clone followed by the repository URL, then cd STHIRA-AI. Each creates only their own branch with git switch -c BRANCH and git push -u origin HEAD. Use priya-ai, balu-frontend or pooja-verification. Commit specific files only. Update from main with git fetch origin then git merge origin/main on a clean branch. Never force push. Record progress in docs/STATUS.md through Chethan.
