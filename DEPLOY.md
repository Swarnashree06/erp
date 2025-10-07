Deploying the MiniERP app

Option A — Render (easy, free tier available)
1. Create a GitHub repo and push this project (see commands below).
2. Sign in to Render and create a new Web Service connected to your GitHub repo.
3. Build command: pip install -r requirements.txt
4. Start command: gunicorn -b 0.0.0.0:$PORT app:app
5. Set environment variables in Render: SECRET_KEY (optional)

Option B — Heroku (if available)
1. Create a Heroku app and connect GitHub repo or use git push heroku main.
2. Ensure Procfile exists (provided).
3. Set config vars on Heroku: SECRET_KEY if desired.

Local: Git and GitHub steps (PowerShell)

```powershell
cd 'D:\projects\ERP project'
# initialize git repo if not already
if (-not (Test-Path .git)) { git init; git branch -M main }
git add .
git commit -m "Initial MiniERP demo"
# replace <username> with your GitHub username
git remote add origin https://github.com/Swarnashree06/mini-erp-demo.git
git push -u origin main
```

CI: A GitHub Actions workflow `ci.yml` is included to run tests on push to main.

Notes
- For public exposure, use a hosted service (Render/Heroku) or a proper server with reverse proxy.
- The dev server (flask run) should NOT be used in production.
