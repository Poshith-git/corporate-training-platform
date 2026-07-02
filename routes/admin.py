from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func

from database.db import db
from models.user import User
from models.department import Department
from models.course import Course
from models.assignment import Assignment
from models.result import Result
from utils.decorators import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
@login_required
@role_required("admin")
def _guard():
    """Applies auth + role checks to every route in this blueprint."""
    pass


@admin_bp.route("/dashboard")
def dashboard():
    total_employees = User.query.filter_by(role="employee").count()
    total_courses = Course.query.count()

    # Pending = assignments not yet completed (assigned or in_progress)
    pending_assignments = Assignment.query.filter(Assignment.status != "completed").count()

    avg_score = db.session.query(func.avg(Result.score)).scalar() or 0
    total_results = Result.query.count()
    passed_results = Result.query.filter_by(status="pass").count()
    pass_percentage = (passed_results / total_results * 100) if total_results else 0

    stats = {
        "total_employees": total_employees,
        "total_courses": total_courses,
        "pending_assignments": pending_assignments,
        "avg_score": round(avg_score, 1),
        "pass_percentage": round(pass_percentage, 1),
    }
    return render_template("admin/dashboard.html", stats=stats)


# ---------- Departments ----------

@admin_bp.route("/departments", methods=["GET", "POST"])
def departments():
    if request.method == "POST":
        name = request.form.get("department_name", "").strip()
        if name:
            if Department.query.filter_by(department_name=name).first():
                flash("Department already exists.", "warning")
            else:
                db.session.add(Department(department_name=name))
                db.session.commit()
                flash("Department added.", "success")
        return redirect(url_for("admin.departments"))

    all_departments = Department.query.all()
    return render_template("admin/departments.html", departments=all_departments)


@admin_bp.route("/departments/<int:dept_id>/delete", methods=["POST"])
def delete_department(dept_id):
    dept = Department.query.get_or_404(dept_id)
    db.session.delete(dept)
    db.session.commit()
    flash("Department removed.", "info")
    return redirect(url_for("admin.departments"))


# ---------- Employees & Trainers ----------

@admin_bp.route("/employees", methods=["GET", "POST"])
def employees():
    return _manage_users(role="employee", template="admin/employees.html")


@admin_bp.route("/trainers", methods=["GET", "POST"])
def trainers():
    return _manage_users(role="trainer", template="admin/trainers.html")


def _manage_users(role, template):
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        department_id = request.form.get("department_id") or None

        if not (name and email and password):
            flash("All fields are required.", "warning")
        elif User.query.filter_by(email=email).first():
            flash("A user with that email already exists.", "warning")
        else:
            user = User(name=name, email=email, role=role, department_id=department_id)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash(f"{role.capitalize()} added.", "success")
        return redirect(url_for(f"admin.{role}s"))

    users = User.query.filter_by(role=role).all()
    all_departments = Department.query.all()
    return render_template(template, users=users, departments=all_departments)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    role = user.role
    db.session.delete(user)
    db.session.commit()
    flash("User removed.", "info")
    return redirect(url_for(f"admin.{role}s") if role in ("employee", "trainer") else url_for("admin.dashboard"))


# ---------- Courses ----------

@admin_bp.route("/courses", methods=["GET", "POST"])
def courses():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        trainer_id = request.form.get("trainer_id")
        department_id = request.form.get("department_id") or None

        if not (title and trainer_id):
            flash("Title and trainer are required.", "warning")
        else:
            course = Course(
                title=title,
                description=description,
                trainer_id=trainer_id,
                department_id=department_id,
            )
            db.session.add(course)
            db.session.commit()
            flash("Course created.", "success")
        return redirect(url_for("admin.courses"))

    all_courses = Course.query.all()
    trainers_list = User.query.filter_by(role="trainer").all()
    all_departments = Department.query.all()
    return render_template(
        "admin/courses.html",
        courses=all_courses,
        trainers=trainers_list,
        departments=all_departments,
    )


@admin_bp.route("/courses/<int:course_id>/assign", methods=["GET", "POST"])
def assign_course(course_id):
    course = Course.query.get_or_404(course_id)

    if request.method == "POST":
        employee_ids = request.form.getlist("employee_ids")
        added = 0
        for emp_id in employee_ids:
            exists = Assignment.query.filter_by(employee_id=emp_id, course_id=course.id).first()
            if not exists:
                db.session.add(Assignment(employee_id=emp_id, course_id=course.id))
                added += 1
        db.session.commit()
        flash(f"Course assigned to {added} employee(s).", "success")
        return redirect(url_for("admin.courses"))

    employees_list = User.query.filter_by(role="employee").all()
    already_assigned_ids = {a.employee_id for a in course.assignments}
    return render_template(
        "admin/assign_course.html",
        course=course,
        employees=employees_list,
        already_assigned_ids=already_assigned_ids,
    )


# ---------- Reports ----------

@admin_bp.route("/reports")
def reports():
    assignments = Assignment.query.all()
    results = Result.query.all()
    return render_template("admin/reports.html", assignments=assignments, results=results)
