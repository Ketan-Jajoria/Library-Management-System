from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.book import Book
from app.models.reservation import Reservation
from app.models.issue import Issue
from app.models.activity_log import log_action

student_bp = Blueprint("student", __name__, url_prefix="/student")

# -------------------
# 🔹 Student Dashboard
# -------------------
@student_bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.is_student():
        return "Unauthorized", 403

    # Fetch student reservations and active issues
    reservations = Reservation.query.filter_by(student_id=current_user.id).all()
    issues = Issue.query.filter_by(student_id=current_user.id, returned_at=None).all()

    return render_template(
        "student/dashboard.html",
        student=current_user,
        reservations=reservations,
        issues=issues,
    )

# -------------------
# 🔹 Browse Books
# -------------------
@student_bp.route("/books")
@login_required
def browse_books():
    if not current_user.is_student():
        return "Unauthorized", 403

    books = Book.query.all()
    return render_template("student/browse_books.html", books=books)

# -------------------
# 🔹 Reserve Book
# -------------------
@student_bp.route("/reserve/<int:book_id>")
@login_required
def reserve_book(book_id):
    if not current_user.is_student():
        return "Unauthorized", 403

    book = Book.query.get_or_404(book_id)

    # ✅ Check availability (implement Book.is_available() in model)
    if hasattr(book, "is_available") and not book.is_available():
        flash("Book is not available for reservation.", "danger")
        return redirect(url_for("student.browse_books"))

    reservation = Reservation(student_id=current_user.id, book_id=book.id)
    db.session.add(reservation)
    db.session.commit()

    # ✅ Log activity
    log_action(current_user.id, f"Reserved book '{book.title}'")

    flash("Book reserved successfully! Await librarian approval.", "success")
    return redirect(url_for("student.dashboard"))

# -------------------
# 🔹 View Issues
# -------------------
@student_bp.route("/issues")
@login_required
def view_issues():
    if not current_user.is_student():
        return "Unauthorized", 403

    issues = Issue.query.filter_by(student_id=current_user.id).all()
    return render_template("student/issues.html", issues=issues)
