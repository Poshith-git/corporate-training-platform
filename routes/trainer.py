from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user

from database.db import db
from models.course import Course, Module
from models.quiz import Quiz, Question
from models.assignment import Assignment
from models.result import Result
from utils.decorators import role_required
from utils.storage import save_upload

trainer_bp = Blueprint("trainer", __name__, url_prefix="/trainer")


@trainer_bp.before_request
@login_required
@role_required("trainer")
def _guard():
    pass


def _own_course_or_404(course_id):
    course = Course.query.get_or_404(course_id)
    if course.trainer_id != current_user.id:
        from flask import abort
        abort(403)
    return course


@trainer_bp.route("/dashboard")
def dashboard():
    my_courses = Course.query.filter_by(trainer_id=current_user.id).all()
    return render_template("trainer/dashboard.html", courses=my_courses)


@trainer_bp.route("/courses", methods=["GET", "POST"])
def courses():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if not title:
            flash("Title is required.", "warning")
        else:
            course = Course(title=title, description=description, trainer_id=current_user.id)
            db.session.add(course)
            db.session.commit()
            flash("Course created.", "success")
        return redirect(url_for("trainer.courses"))

    my_courses = Course.query.filter_by(trainer_id=current_user.id).all()
    return render_template("trainer/courses.html", courses=my_courses)


@trainer_bp.route("/courses/<int:course_id>/modules", methods=["GET", "POST"])
def modules(course_id):
    course = _own_course_or_404(course_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Module title is required.", "warning")
            return redirect(url_for("trainer.modules", course_id=course.id))

        try:
            pdf_path = save_upload(
                request.files.get("pdf_file"), "pdf", current_app.config["ALLOWED_PDF_EXTENSIONS"]
            )
            ppt_path = save_upload(
                request.files.get("ppt_file"), "ppt", current_app.config["ALLOWED_PPT_EXTENSIONS"]
            )
            video_path = save_upload(
                request.files.get("video_file"), "video", current_app.config["ALLOWED_VIDEO_EXTENSIONS"]
            )
        except ValueError as e:
            flash(str(e), "danger")
            return redirect(url_for("trainer.modules", course_id=course.id))

        module = Module(
            course_id=course.id,
            title=title,
            pdf_path=pdf_path,
            ppt_path=ppt_path,
            video_path=video_path,
            order_index=len(course.modules),
        )
        db.session.add(module)
        db.session.commit()
        flash("Module uploaded.", "success")
        return redirect(url_for("trainer.modules", course_id=course.id))

    return render_template("trainer/modules.html", course=course)


@trainer_bp.route("/courses/<int:course_id>/quiz", methods=["GET", "POST"])
def quiz(course_id):
    course = _own_course_or_404(course_id)
    quiz_obj = course.quiz

    if request.method == "POST":
        if quiz_obj is None:
            passing_marks = request.form.get("passing_marks", 60)
            quiz_obj = Quiz(course_id=course.id, passing_marks=passing_marks)
            db.session.add(quiz_obj)
            db.session.commit()

        question_text = request.form.get("question", "").strip()
        if question_text:
            question = Question(
                quiz_id=quiz_obj.id,
                question=question_text,
                option_a=request.form.get("option_a", "").strip(),
                option_b=request.form.get("option_b", "").strip(),
                option_c=request.form.get("option_c", "").strip(),
                option_d=request.form.get("option_d", "").strip(),
                correct_answer=request.form.get("correct_answer", "a"),
            )
            db.session.add(question)
            db.session.commit()
            flash("Question added.", "success")
        return redirect(url_for("trainer.quiz", course_id=course.id))

    return render_template("trainer/quiz.html", course=course, quiz=quiz_obj)


@trainer_bp.route("/courses/<int:course_id>/questions/<int:question_id>/delete", methods=["POST"])
def delete_question(course_id, question_id):
    course = _own_course_or_404(course_id)
    question = Question.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    flash("Question removed.", "info")
    return redirect(url_for("trainer.quiz", course_id=course.id))


@trainer_bp.route("/courses/<int:course_id>/progress")
def progress(course_id):
    course = _own_course_or_404(course_id)
    assignments = Assignment.query.filter_by(course_id=course.id).all()
    results = []
    if course.quiz:
        results = Result.query.filter_by(quiz_id=course.quiz.id).all()
    return render_template("trainer/progress.html", course=course, assignments=assignments, results=results)
