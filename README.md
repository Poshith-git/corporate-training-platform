# Corporate Training and Assessment Platform (P29)

A Flask-based web application developed as part of the **AWS Academy Cloud Architecting Project (P29)**. The platform enables organizations to manage employee training programs, assessments, certifications, and progress tracking through dedicated Admin, Trainer, and Employee portals.

The project is developed and tested locally using **SQLite** and is designed for seamless deployment to the **AWS Academy Sandbox** using Amazon EC2, Amazon RDS, Amazon S3, AWS Lambda, and Amazon CloudWatch.

---

# Features

## Admin (HR)

- Manage Departments
- Manage Trainers
- Manage Employees
- Assign Courses to Employees
- View Reports and Training Analytics

## Trainer

- Create and Manage Courses
- Add Training Modules
- Upload PDF, PPT, and Video Materials
- Create MCQ Quizzes
- Monitor Employee Progress

## Employee

- View Assigned Courses
- Access Training Materials
- Complete Modules
- Attempt Quizzes
- Download Course Completion Certificate
- Earn XP Points
- View Leaderboard and Badges

---

# Tech Stack

### Backend
- Python
- Flask
- Flask-Login
- Flask-SQLAlchemy

### Frontend
- HTML5
- Bootstrap 5
- CSS
- JavaScript

### Database

**Local Development**
- SQLite

**AWS Deployment**
- Amazon RDS (MySQL)

### File Storage

**Local Development**
- Local File System

**AWS Deployment**
- Amazon S3

### Certificate Generation

- ReportLab (PDF)

---

# Project Structure

```
CorporateTrainingPlatform/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── seed.py
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── models/
│   ├── user.py
│   ├── department.py
│   ├── course.py
│   ├── assignment.py
│   ├── progress.py
│   ├── quiz.py
│   └── result.py
│
├── routes/
│   ├── auth.py
│   ├── admin.py
│   ├── trainer.py
│   └── employee.py
│
├── templates/
│
├── static/
│   ├── css/
│   ├── uploads/
│   └── certificates/
│
└── utils/
    ├── certificate_generator.py
    ├── decorators.py
    ├── gamification.py
    └── storage.py
```

---

# Requirements

- Python 3.11 or above
- Git
- VS Code (Recommended)

---

# Local Installation

## 1. Clone the Repository

```bash
git clone https://github.com/Poshith-git/corporate-training-platform.git

cd corporate-training-platform
```

---

## 2. Create a Virtual Environment

```bash
python -m venv .venv
```

---

## 3. Activate the Virtual Environment

### Windows (PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

### Windows (Command Prompt)

```cmd
.venv\Scripts\activate
```

### macOS / Linux

```bash
source .venv/bin/activate
```

---

## 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Initialize the Database

Run the seed script to create the SQLite database, tables, demo users, and sample course.

```bash
python seed.py
```

Expected Output:

```
Seed complete.

Admin login:
admin@company.com

Trainer login:
trainer@company.com

Employee login:
employee@company.com
```

---

## 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

# Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@company.com | Admin@123 |
| Trainer | trainer@company.com | Trainer@123 |
| Employee | employee@company.com | Employee@123 |
| Employee | jane@company.com | Employee@123 |
| Employee | raj@company.com | Employee@123 |

---

# Core Workflow

```
Admin
    │
    ├── Create Departments
    ├── Add Trainers
    ├── Add Employees
    └── Assign Courses
            │
            ▼
Trainer
    │
    ├── Create Courses
    ├── Add Modules
    ├── Upload Learning Materials
    └── Create Quiz
            │
            ▼
Employee
    │
    ├── View Assigned Course
    ├── Complete Modules
    ├── Attempt Quiz
    ├── Receive Certificate
    ├── Earn XP
    └── View Leaderboard
```

---

# Gamification

The platform includes a lightweight gamification system to encourage employee engagement.

Features include:

- XP Points
- Progress Tracking
- Leaderboard
- Achievement Badge after earning 100+ XP

---

# AWS Academy Sandbox Deployment

The application has been designed for deployment within the AWS Academy Sandbox environment.

## AWS Services Used

| Local Development | AWS Deployment |
|------------------|----------------|
| SQLite | Amazon RDS (MySQL) |
| Local File Storage | Amazon S3 |
| Flask Development Server | Amazon EC2 |
| Application Logs | Amazon CloudWatch |
| Quiz Automation (Optional) | AWS Lambda |

The migration to AWS requires configuration changes only and does not require major application code changes.

---

# Future Enhancements

- Amazon S3 Integration
- Amazon RDS Integration
- AWS Lambda Quiz Processing
- HR System Integration
- Email Notifications
- Enhanced Analytics Dashboard

---

# Notes

- Passwords are securely hashed using Werkzeug.
- Training materials support PDF, PPT/PPTX, and Video formats.
- Certificates are automatically generated as PDF files when employees successfully complete course assessments.
- Local development uses SQLite for simplicity.
- AWS deployment replaces SQLite with Amazon RDS (MySQL).

---

# Team Project

**Project:** P29 – Corporate Training and Assessment Platform



---

# License

This project is developed for academic purposes 