from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, abort
from flask_login import login_required, current_user

from database.db import db
from models.course import Course, Module
from models.assignment import Assignment
from models.quiz import Question
from models.result import Result, Certificate
from models.progress import ModuleCompletion
from utils.decorators import role_required
from utils.certificate_generator import generate_certificate
from utils.gamification import get_current_badge, get_next_badge

employee_bp = Blueprint("employee", __name__, url_prefix="/employee")


@employee_bp.before_request
@login_required
@role_required("employee")
def _guard():
    pass


def _own_assignment_or_404(course_id):
    assignment = Assignment.query.filter_by(employee_id=current_user.id, course_id=course_id).first()
    if not assignment:
        abort(403)
    return assignment


def _course_progress(course, employee_id):
    """Returns (completed_count, total_count, percentage) for a course's modules."""
    total = len(course.modules)
    if total == 0:
        return 0, 0, 0
    module_ids = [m.id for m in course.modules]
    completed = ModuleCompletion.query.filter(
        ModuleCompletion.employee_id == employee_id,
        ModuleCompletion.module_id.in_(module_ids),
    ).count()
    percentage = round((completed / total) * 100)
    return completed, total, percentage


@employee_bp.route("/dashboard")
def dashboard():
    assignments = Assignment.query.filter_by(employee_id=current_user.id).all()

    course_progress = {}
    for a in assignments:
        completed, total, pct = _course_progress(a.course, current_user.id)
        course_progress[a.course.id] = {"completed": completed, "total": total, "pct": pct}

    badge_name, badge_icon = get_current_badge(current_user.id)

    return render_template(
        "employee/dashboard.html",
        assignments=assignments,
        xp=current_user.xp_points,
        course_progress=course_progress,
        badge_name=badge_name,
        badge_icon=badge_icon,
    )


@employee_bp.route("/courses/<int:course_id>")
def course_detail(course_id):
    assignment = _own_assignment_or_404(course_id)
    course = Course.query.get_or_404(course_id)

    if assignment.status == "assigned":
        assignment.status = "in_progress"
        db.session.commit()

    completed_module_ids = {
        mc.module_id
        for mc in ModuleCompletion.query.filter_by(employee_id=current_user.id).all()
    }
    completed, total, pct = _course_progress(course, current_user.id)
    all_modules_done = total > 0 and completed == total

    already_attempted = False
    already_passed = False
    if course.quiz:
        result = Result.query.filter_by(employee_id=current_user.id, quiz_id=course.quiz.id).first()
        already_attempted = result is not None
        already_passed = result is not None and result.status == "pass"

    certificate = Certificate.query.filter_by(employee_id=current_user.id, course_id=course.id).first()

    return render_template(
        "employee/course_detail.html",
        course=course,
        assignment=assignment,
        completed_module_ids=completed_module_ids,
        completed=completed,
        total=total,
        pct=pct,
        all_modules_done=all_modules_done,
        already_attempted=already_attempted,
        already_passed=already_passed,
        certificate=certificate,
    )


@employee_bp.route("/courses/<int:course_id>/modules/<int:module_id>/complete", methods=["POST"])
def complete_module(course_id, module_id):
    _own_assignment_or_404(course_id)
    module = Module.query.get_or_404(module_id)
    if module.course_id != course_id:
        abort(404)

    existing = ModuleCompletion.query.filter_by(
        employee_id=current_user.id, module_id=module_id
    ).first()
    if not existing:
        db.session.add(ModuleCompletion(employee_id=current_user.id, module_id=module_id))
        current_user.xp_points = (current_user.xp_points or 0) + current_app.config["XP_PER_MODULE_COMPLETE"]
        db.session.commit()
        flash(f"Module marked complete! +{current_app.config['XP_PER_MODULE_COMPLETE']} XP", "success")
    else:
        flash("Module already marked complete.", "info")

    return redirect(url_for("employee.course_detail", course_id=course_id))


@employee_bp.route("/courses/<int:course_id>/quiz", methods=["GET", "POST"])
def take_quiz(course_id):
    assignment = _own_assignment_or_404(course_id)
    course = Course.query.get_or_404(course_id)

    if not course.quiz:
        flash("No quiz available for this course yet.", "info")
        return redirect(url_for("employee.course_detail", course_id=course.id))

    quiz = course.quiz
    questions = quiz.questions

    # Quiz is locked until every module is marked complete
    completed, total, _ = _course_progress(course, current_user.id)
    if total > 0 and completed < total:
        flash("Complete all modules before attempting the quiz.", "warning")
        return redirect(url_for("employee.course_detail", course_id=course.id))

    # One attempt only
    existing_result = Result.query.filter_by(employee_id=current_user.id, quiz_id=quiz.id).first()
    if existing_result:
        flash("You have already attempted this quiz. Only one attempt is allowed.", "info")
        return redirect(url_for("employee.course_detail", course_id=course.id))

    if request.method == "POST":
        if not questions:
            flash("This quiz has no questions yet.", "warning")
            return redirect(url_for("employee.course_detail", course_id=course.id))

        correct = 0
        for q in questions:
            submitted = request.form.get(f"question_{q.id}")
            if submitted == q.correct_answer:
                correct += 1

        score = round((correct / len(questions)) * 100, 1)
        status = "pass" if score >= quiz.passing_marks else "fail"

        result = Result(employee_id=current_user.id, quiz_id=quiz.id, score=score, status=status)
        db.session.add(result)

        if status == "pass":
            assignment.status = "completed"
            current_user.xp_points = (current_user.xp_points or 0) + current_app.config["XP_PER_QUIZ_PASS"]
            db.session.commit()

            existing_cert = Certificate.query.filter_by(
                employee_id=current_user.id, course_id=course.id
            ).first()
            if not existing_cert:
                cert_path = generate_certificate(
                    current_user.name, course.title, current_app.config["CERTIFICATE_FOLDER"]
                )
                cert = Certificate(
                    employee_id=current_user.id, course_id=course.id, certificate_path=cert_path
                )
                db.session.add(cert)
        db.session.commit()

        flash(f"You scored {score}% — {'Passed!' if status == 'pass' else 'Failed.'}",
              "success" if status == "pass" else "danger")
        return redirect(url_for("employee.course_detail", course_id=course.id))

    return render_template("employee/quiz.html", course=course, quiz=quiz, questions=questions)


@employee_bp.route("/leaderboard")
def leaderboard():
    from models.user import User
    top_employees = (
        User.query.filter_by(role="employee").order_by(User.xp_points.desc()).limit(10).all()
    )
    badges = {emp.id: get_current_badge(emp.id) for emp in top_employees}
    return render_template("employee/leaderboard.html", employees=top_employees, badges=badges)


@employee_bp.route("/profile")
def profile():
    badge_name, badge_icon = get_current_badge(current_user.id)
    next_badge = get_next_badge(current_user.id)
    return render_template(
        "employee/profile.html",
        badge_name=badge_name,
        badge_icon=badge_icon,
        next_badge=next_badge,
    )
