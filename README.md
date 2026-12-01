# Lab 7 – CI/CD Pipelines with Jenkins and GitHub Actions

A small Flask service (**Student Grade API**) with two CI/CD pipelines that do the same job:

| Pipeline | Runs on | File |
|---|---|---|
| Jenkins | Your laptop (Jenkins in Docker Desktop) | `Jenkinsfile` |
| GitHub Actions | GitHub-hosted Ubuntu runners | `.github/workflows/ci-cd.yml` |

Both pipelines: **checkout → install → lint (flake8) → test (pytest + coverage) → build Docker image → smoke test → deploy**.

## Project layout

```
devops-lab7-cicd/
├── app/                      Flask application
│   ├── main.py               HTTP routes
│   └── grading.py            grade calculation logic
├── tests/test_app.py         23 unit + integration tests
├── Dockerfile                image for the app
├── Jenkinsfile               Jenkins declarative pipeline
├── .github/workflows/ci-cd.yml   GitHub Actions workflow
├── jenkins/
│   ├── Dockerfile            Jenkins + Docker CLI + Python
│   ├── plugins.txt           pre-installed plugins
│   └── docker-compose.yml    starts Jenkins on http://localhost:8080
├── requirements.txt / requirements-dev.txt
└── .flake8, pytest.ini, .gitignore, .dockerignore, .gitattributes
```

## API

| Method | Path | Example response |
|---|---|---|
| GET | `/` | app name, version, host |
| GET | `/health` | `{"status": "UP", "version": "7"}` |
| GET | `/api/grade/86` | `{"marks": 86.0, "grade": "A+"}` |
| POST | `/api/result` body `{"name":"Reno","marks":[88,92,79]}` | total, percentage, grade, PASS/FAIL |

## Run locally (optional)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
flake8 app tests
pytest --cov=app
python -m app.main            # http://localhost:5000
```

## 1. GitHub Actions

```bash
git init -b main
git add .
git commit -m "Lab 7: CI/CD with Jenkins and GitHub Actions"
git remote add origin https://github.com/<your-username>/devops-lab7-cicd.git
git push -u origin main
```

Open the repo's **Actions** tab. Jobs: `Lint & Test` (Python 3.11 / 3.12 / 3.13) → `Build, Smoke Test & Push Image` → `Deploy & Verify Release`.
The image is pushed to `ghcr.io/<your-username-lowercase>/devops-lab7-cicd`.

## 2. Jenkins (on your laptop)

```bash
cd jenkins
docker compose up -d --build
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open http://localhost:8080, paste the password, choose **Install suggested plugins**, create the admin user.
2. **New Item** → name `grade-api-pipeline` → **Pipeline** → OK.
3. Pipeline → Definition: **Pipeline script from SCM** → SCM: **Git** → Repository URL: your GitHub repo → Branch: `*/main` → Script Path: `Jenkinsfile` → Save.
4. **Build Now**. When it finishes, open http://localhost:5000.

After the first build Jenkins polls GitHub every ~2 minutes, so every `git push` triggers both pipelines.
Use **Build with Parameters → REQUIRE_APPROVAL** to add a manual approval gate before production.

## Clean up

```bash
docker rm -f grade-api-prod
cd jenkins && docker compose down        # add -v to also delete Jenkins data
```
