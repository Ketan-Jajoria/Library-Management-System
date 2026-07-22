from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.activity_log import ActivityLog

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# -------------------
# 🔹 Admin Dashboard
# -------------------
@admin_bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.is_admin():
        return "Unauthorized", 403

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
# 🔹 Manage Users
# -------------------
@admin_bp.route("/users")
@login_required
def manage_users():
    if not current_user.is_admin():
        return "Unauthorized", 403

    users = User.query.all()
    return render_template("admin/manage_users.html", users=users)

# -------------------
# 🔹 View Logs
# -------------------
@admin_bp.route("/logs")
@login_required
def view_logs():
    if not current_user.is_admin():
        return "Unauthorized", 403

    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template("admin/logs.html", logs=logs)

# -------------------
# 🔹 Delete User
# -------------------
@admin_bp.route("/delete_user/<int:user_id>")
@login_required
def delete_user(user_id):
    if not current_user.is_admin():
        return "Unauthorized", 403

    user = User.query.get_or_404(user_id)

    # Prevent deleting other admins
    if user.role == "admin":
        flash("Admin accounts cannot be deleted.", "danger")
        return redirect(url_for("admin.manage_users"))

    db.session.delete(user)
    db.session.commit()

    # Log activity
    log = ActivityLog(user_id=current_user.id, action=f"Deleted user {user.username}")
    db.session.add(log)
    db.session.commit()

    flash(f"User {user.username} deleted successfully!", "success")
    return redirect(url_for("admin.manage_users"))
