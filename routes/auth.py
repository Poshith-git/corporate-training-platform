from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from database.db import db
from models.user import User

auth_bp = Blueprint("auth", __name__)


def _redirect_for_role(user):
    if user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    if user.role == "trainer":
        return redirect(url_for("trainer.dashboard"))
    return redirect(url_for("employee.dashboard"))


@auth_bp.route("/", methods=["GET"])
def index():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f"Welcome back, {user.name}!", "success")
            return _redirect_for_role(user)

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
