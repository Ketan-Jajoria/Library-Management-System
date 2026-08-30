from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from functools import wraps
from app import db, mail
from flask_mail import Message
from app.models.user import User
from app.models.activity_log import ActivityLog, log_action

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# -------------------
# 🔹 Admin Access Decorator
# -------------------
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# -------------------
# 🔹 Admin Dashboard
# -------------------
@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    # Fetch system stats
    total_users = User.query.count()
    total_admins = User.query.filter_by(role="admin").count()
    total_librarians = User.query.filter_by(role="librarian").count()
    total_students = User.query.filter_by(role="student").count()

    # Fetch recent activity logs
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(10).all()

    return render_template(
        "admin/dashboard.html",
        admin=current_user,
        total_users=total_users,
        total_admins=total_admins,
        total_librarians=total_librarians,
        total_students=total_students,
        logs=logs,
    )

# -------------------
# 🔹 Manage Users (with pagination)
# -------------------
@admin_bp.route("/users")
@login_required
@admin_required
def manage_users():
    page = request.args.get("page", 1, type=int)
    users = User.query.paginate(page=page, per_page=20)
    return render_template("admin/manage_users.html", users=users)

# -------------------
# 🔹 View Logs (with pagination)
# -------------------
@admin_bp.route("/logs")
@login_required
@admin_required
def view_logs():
    page = request.args.get("page", 1, type=int)
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).paginate(page=page, per_page=30)
    return render_template("admin/logs.html", logs=logs)

# -------------------
# 🔹 Delete User
# -------------------
@admin_bp.route("/delete_user/<int:user_id>")
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    # Prevent deleting other admins
    if user.role == "admin":
        flash("Admin accounts cannot be deleted.", "danger")
        return redirect(url_for("admin.manage_users"))

    try:
        db.session.delete(user)
        db.session.commit()

        # Log activity using helper
        log_action(current_user.id, f"Deleted user {user.username}")

        flash(f"User {user.username} deleted successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash("An error occurred while deleting the user.", "danger")

    return redirect(url_for("admin.manage_users"))

# -------------------
# 🔹 Send Email to User
# -------------------
@admin_bp.route("/send_email/<int:user_id>", methods=["GET", "POST"])
@login_required
@admin_required
def send_email(user_id):
    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        subject = request.form.get("subject")
        body = request.form.get("body")

        if not subject or not body:
            flash("Subject and body are required.", "danger")
            return redirect(url_for("admin.send_email", user_id=user.id))

        try:
            msg = Message(
                subject=subject,
                recipients=[user.email],
                body=body
            )
            mail.send(msg)

            # Log the action
            log_action(current_user.id, f"Sent email to {user.username}")

            flash(f"Email sent to {user.username} ({user.email})", "success")
            return redirect(url_for("admin.dashboard"))
        except Exception as e:
            flash("Failed to send email. Please check mail configuration.", "danger")
            return redirect(url_for("admin.send_email", user_id=user.id))

    return render_template("admin/send_email.html", user=user)
