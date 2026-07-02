# Corporate Training and Assessment Platform (P29)

A Flask-based MVP web application for corporate training management,
assessments, progress tracking, and certificate generation — built for
local development first, with a clear upgrade path to AWS Academy Sandbox.

## Features

- **Admin (HR):** manage departments, employees, trainers, courses; assign
  courses to employees; view analytics/reports.
- **Trainer:** create courses, upload PDF/PPT/Video materials, build MCQ
  quizzes, track employee progress.
- **Employee:** view assigned courses, consume materials, attempt quizzes,
  auto-download a generated PDF certificate on passing, view XP/leaderboard.

## Tech Stack

- Backend: Python Flask + Flask-Login + Flask-SQLAlchemy
- Frontend: HTML5, Bootstrap 5, vanilla JS
- Database: MySQL (via PyMySQL)
- Certificates: reportlab (PDF generation)

## Local Setup (Phase 1)

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Create a local MySQL database:
   ```sql
   CREATE DATABASE training_platform;
   ```

4. Copy `.env.example` to `.env` and update `DATABASE_URL`, `SECRET_KEY`:
   ```bash
   cp .env.example .env
   ```

5. Seed the database (creates tables + demo accounts):
   ```bash
   python seed.py
   ```

6. Run the app:
   ```bash
   python app.py
   ```
   Visit http://localhost:5000

### Demo accounts (created by seed.py)

| Role     | Email                | Password      |
|----------|-----------------------|---------------|
| Admin    | admin@company.com     | Admin@123     |
| Trainer  | trainer@company.com   | Trainer@123   |
| Employee | employee@company.com  | Employee@123  |

## Project Structure

```
CorporateTrainingPlatform/
├── app.py                  # App factory + entrypoint
├── config.py                # Config (env-driven)
├── seed.py                  # DB bootstrap script
├── requirements.txt
├── database/db.py           # SQLAlchemy + LoginManager singletons
├── models/                  # ORM models (User, Department, Course, Module,
│                             #   Assignment, Quiz, Question, Result, Certificate)
├── routes/                  # Flask blueprints: auth, admin, trainer, employee
├── utils/                   # storage.py (uploads), certificate_generator.py,
│                             #   decorators.py (role_required)
├── templates/               # Jinja2 templates (base + admin/trainer/employee)
└── static/                  # CSS, uploads, generated certificates
```

## Phase 2: AWS Academy Sandbox Deployment

This app is designed so only configuration changes (not code rewrites) are
needed to move to AWS:

| Local (Phase 1)        | AWS (Phase 2)                          |
|-------------------------|------------------------------------------|
| Local MySQL             | Amazon RDS (MySQL) — update `DATABASE_URL` |
| `static/uploads/` folder | Amazon S3 — set `USE_S3=true`, implement boto3 calls in `utils/storage.py` |
| `python app.py`         | Amazon EC2 (run with gunicorn + nginx)  |
| N/A                      | AWS Lambda — optionally move quiz scoring/certificate generation to a Lambda function |
| N/A                      | Amazon CloudWatch — attach for logs/metrics |

Only allowed AWS services per project constraints: EC2, RDS, S3, Lambda,
CloudWatch, and (optionally) SNS. No Elastic Beanstalk, Docker/Kubernetes,
or microservices — keep this as a single monolithic Flask app.

## Notes

- Passwords are hashed with Werkzeug's `generate_password_hash`.
- File upload types are restricted via `config.py` (`ALLOWED_*_EXTENSIONS`).
- Certificates are generated automatically as PDFs when an employee passes
  a course quiz (see `utils/certificate_generator.py`).
- Gamification is intentionally simple: XP points + a leaderboard + an
  "Achiever" badge shown at 100+ XP — no complex reward engine.
