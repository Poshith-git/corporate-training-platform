"""
Run this once after setting up the database to create tables and demo data:
departments, an admin, a trainer, employees, a demo course with modules,
and a quiz with questions — enough to fully demo the employee learning flow
without any manual setup.

Usage:
    python seed.py
"""

from app import create_app
from database.db import db
from models.user import User
from models.department import Department
from models.course import Course, Module
from models.quiz import Quiz, Question
from models.assignment import Assignment

app = create_app()

with app.app_context():
    db.create_all()

    if User.query.filter_by(email="admin@company.com").first():
        print("Database already seeded.")
    else:
        # ---------- Departments ----------
        dept_general = Department(department_name="General")
        dept_engineering = Department(department_name="Engineering")
        dept_hr = Department(department_name="Human Resources")
        db.session.add_all([dept_general, dept_engineering, dept_hr])
        db.session.commit()

        # ---------- Admin ----------
        admin = User(name="HR Admin", email="admin@company.com", role="admin", department_id=dept_hr.id)
        admin.set_password("Admin@123")
        db.session.add(admin)

        # ---------- Trainer ----------
        trainer = User(name="Sample Trainer", email="trainer@company.com", role="trainer", department_id=dept_engineering.id)
        trainer.set_password("Trainer@123")
        db.session.add(trainer)

        # ---------- Employees ----------
        employee1 = User(name="Sample Employee", email="employee@company.com", role="employee", department_id=dept_engineering.id)
        employee1.set_password("Employee@123")

        employee2 = User(name="Jane Employee", email="jane@company.com", role="employee", department_id=dept_general.id)
        employee2.set_password("Employee@123")

        employee3 = User(name="Raj Employee", email="raj@company.com", role="employee", department_id=dept_hr.id)
        employee3.set_password("Employee@123")

        db.session.add_all([employee1, employee2, employee3])
        db.session.commit()

        # ---------- Demo Course ----------
        course = Course(
            title="Workplace Safety 101",
            description="An introductory course on workplace safety practices.",
            trainer_id=trainer.id,
            department_id=dept_engineering.id,
        )
        db.session.add(course)
        db.session.commit()

        # ---------- Modules ----------
        module1 = Module(course_id=course.id, title="Introduction to Workplace Safety", order_index=0)
        module2 = Module(course_id=course.id, title="Emergency Procedures", order_index=1)
        db.session.add_all([module1, module2])
        db.session.commit()

        # ---------- Quiz ----------
        quiz = Quiz(course_id=course.id, passing_marks=60)
        db.session.add(quiz)
        db.session.commit()

        questions = [
            Question(
                quiz_id=quiz.id,
                question="What should you do first in case of a fire?",
                option_a="Continue working",
                option_b="Alert others and evacuate",
                option_c="Take the elevator",
                option_d="Ignore it",
                correct_answer="b",
            ),
            Question(
                quiz_id=quiz.id,
                question="How often should safety drills be conducted?",
                option_a="Never",
                option_b="Once every 5 years",
                option_c="Regularly, as per company policy",
                option_d="Only after an incident",
                correct_answer="c",
            ),
            Question(
                quiz_id=quiz.id,
                question="Who is responsible for workplace safety?",
                option_a="Only the safety officer",
                option_b="Only management",
                option_c="Everyone in the organization",
                option_d="Only new employees",
                correct_answer="c",
            ),
        ]
        db.session.add_all(questions)
        db.session.commit()

        # ---------- Assign course to employees ----------
        db.session.add_all([
            Assignment(employee_id=employee1.id, course_id=course.id),
            Assignment(employee_id=employee2.id, course_id=course.id),
        ])
        db.session.commit()

        print("Seed complete.")
        print("  Admin login:    admin@company.com / Admin@123")
        print("  Trainer login:  trainer@company.com / Trainer@123")
        print("  Employee login: employee@company.com / Employee@123")
        print("  Employee login: jane@company.com / Employee@123")
        print("  Employee login: raj@company.com / Employee@123")
        print()
        print("  Demo course 'Workplace Safety 101' created with 2 modules,")
        print("  a 3-question quiz, and assigned to 2 employees.")
