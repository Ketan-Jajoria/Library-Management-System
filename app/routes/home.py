from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
from app.models.activity_log import log_action

home_bp = Blueprint("home", __name__)

@home_bp.route("/")
def index():
    # If user is logged in, redirect them to their role dashboard
    if current_user.is_authenticated:
        log_action(current_user.id, "Visited home")

        if current_user.is_admin():
            return redirect(url_for("admin.dashboard"))
        elif current_user.is_librarian():
            return redirect(url_for("librarian.dashboard"))
        elif current_user.is_student():
            return redirect(url_for("student.dashboard"))

    # If not logged in, show public home page
    return render_template("home.html")

