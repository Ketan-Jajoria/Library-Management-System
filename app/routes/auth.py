from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db, login_manager
from app.models.user import User
from app.models.student import Student
from app.models.librarian import Librarian
from app.models.admin import Admin
from app.models.activity_log import log_action

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

# -------------------
# 🔹 Flask-Login user loader
# -------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------
# 🔹 Login
# -------------------
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Logged in successfully!", "success")

            # ✅ Log activity
            log_action(user.id, f"User logged in with role={user.role}")

            # ✅ Redirect based on role
            if user.is_admin():
                return redirect(url_for("admin.dashboard"))
            elif user.is_librarian():
                return redirect(url_for("librarian.dashboard"))
            elif user.is_student():
                return redirect(url_for("student.dashboard"))
            else:
                return redirect(url_for("main.index"))
        else:
            flash("Invalid credentials", "danger")
    return render_template("auth/login.html")

# -------------------
# 🔹 Logout
# -------------------
@auth_bp.route("/logout")
@login_required
def logout():
    # ✅ Log activity before ending session
    log_action(current_user.id, f"User logged out with role={current_user.role}")

    logout_user()
    flash("You have been logged out.", "info")

    return redirect(url_for("auth.login"))

# -------------------
# 🔹 Register
# -------------------
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        role = request.form.get("role", "student")  # default role is student

        # ✅ Confirm password check
        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for("auth.register"))

        # Check if user already exists
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        if existing_user:
            flash("Username or email already exists!", "danger")
            return redirect(url_for("auth.register"))

        # ✅ Create new user based on role
        if role == "student":
            new_user = Student(username=username, email=email, role=role)
        elif role == "librarian":
            new_user = Librarian(username=username, email=email, role=role)
        elif role == "admin":
            new_user = Admin(username=username, email=email, role=role)
        else:
            new_user = User(username=username, email=email, role=role)

        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        # ✅ Log activity
        log_action(new_user.id, f"User registered with role={new_user.role}")

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")

# -------------------
# 🔹 Reset Password
# -------------------
@auth_bp.route("/reset_password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        email = request.form.get("email")
        user = User.query.filter_by(email=email).first()

        if user:
            # TODO: generate token + send email with reset link
            flash("Password reset link has been sent to your email.", "success")
            log_action(user.id, "Requested password reset")
        else:
            flash("No account found with that email.", "danger")

        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html")
