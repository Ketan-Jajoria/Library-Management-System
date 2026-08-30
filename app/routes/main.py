from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user
from app.models.activity_log import log_action

main_bp = Blueprint("main", __name__)

# -------------------
# 🔹 Homepage
# -------------------
@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        log_action(current_user.id, "Visited home")

        if current_user.is_admin():
            return redirect(url_for("admin.dashboard"))
        elif current_user.is_librarian():
            return redirect(url_for("librarian.dashboard"))
        elif current_user.is_student():
            return redirect(url_for("student.dashboard"))

    # Public homepage for guests
    return render_template("index.html")

# -------------------
# 🔹 About Page
# -------------------
@main_bp.route("/about")
def about():
    return render_template("home/about.html")

# -------------------
# 🔹 Contact Page
# -------------------
@main_bp.route("/contact")
def contact():
    return render_template("home/contact.html")
