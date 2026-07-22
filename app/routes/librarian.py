from flask import Blueprint, render_template, redirect, url_for, flash,request
from flask_login import login_required, current_user
from app import db
from app.models.book import Book
from app.models.reservation import Reservation
from app.models.issue import Issue
from app.models.activity_log import log_action

librarian_bp = Blueprint("librarian", __name__, url_prefix="/librarian")

# -------------------
# 🔹 Librarian Dashboard
# -------------------
@librarian_bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    # Stats
    total_books = Book.query.count()
    pending_reservations = Reservation.query.filter_by(status="pending").count()
    borrowed_books = Issue.query.filter(Issue.returned_at.is_(None)).count()

    # Recent activity logs (last 10)
    logs = current_user.activity_logs[-10:] if current_user.activity_logs else []

    return render_template(
        "librarian/dashboard.html",
        librarian=current_user,
        total_books=total_books,
        pending_reservations=pending_reservations,
        borrowed_books=borrowed_books,
        logs=logs,
    )

# -------------------
# 🔹 Manage Members
# -------------------
@librarian_bp.route("/members")
@login_required
def manage_members():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    from app.models.user import User
    members = User.query.filter_by(role="student").all()

    return render_template("librarian/manage_members.html", members=members)

# -------------------
# 🔹 Manage Books
# -------------------
@librarian_bp.route("/books")
@login_required
def manage_books():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    books = Book.query.all()
    return render_template("librarian/manage_books.html", books=books)

# -------------------
# 🔹 Manage Reservations
# -------------------
@librarian_bp.route("/reservations")
@login_required
def manage_reservations():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    reservations = Reservation.query.all()
    return render_template("librarian/manage_reservations.html", reservations=reservations)

@librarian_bp.route("/approve_reservation/<int:reservation_id>")
@login_required
def approve_reservation(reservation_id):
    if not current_user.is_librarian():
        return "Unauthorized", 403

    reservation = Reservation.query.get_or_404(reservation_id)
    reservation.approve()
    db.session.commit()

    log_action(current_user.id, f"Approved reservation ID={reservation.id}")
    flash("Reservation approved successfully!", "success")
    return redirect(url_for("librarian.manage_reservations"))

@librarian_bp.route("/deny_reservation/<int:reservation_id>")
@login_required
def deny_reservation(reservation_id):
    if not current_user.is_librarian():
        return "Unauthorized", 403

    reservation = Reservation.query.get_or_404(reservation_id)
    reservation.deny()
    db.session.commit()

    log_action(current_user.id, f"Denied reservation ID={reservation.id}")
    flash("Reservation denied.", "danger")
    return redirect(url_for("librarian.manage_reservations"))

# -------------------
# 🔹 Manage Issues (Borrowed Books)
# -------------------
@librarian_bp.route("/issues")
@login_required
def manage_issues():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    issues = Issue.query.all()
    return render_template("librarian/manage_issues.html", issues=issues)

@librarian_bp.route("/mark_returned/<int:issue_id>")
@login_required
def mark_returned(issue_id):
    if not current_user.is_librarian():
        return "Unauthorized", 403

    issue = Issue.query.get_or_404(issue_id)
    issue.mark_returned()
    db.session.commit()

    log_action(current_user.id, f"Marked book ID={issue.book_id} as returned")
    flash("Book marked as returned.", "success")
    return redirect(url_for("librarian.manage_issues"))

# -------------------
# 🔹 Reports
# -------------------
@librarian_bp.route("/reports")
@login_required
def reports():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    total_books = Book.query.count()
    total_reservations = Reservation.query.count()
    total_issues = Issue.query.count()

    return render_template(
        "librarian/reports.html",
        total_books=total_books,
        total_reservations=total_reservations,
        total_issues=total_issues
    )

# -------------------
# 🔹 Borrowings
# -------------------
@librarian_bp.route("/borrowings")
@login_required
def borrowings():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    issues = Issue.query.all()
    return render_template("librarian/borrowings.html", issues=issues)

@librarian_bp.route("/add_book", methods=["GET", "POST"])
@login_required
def add_book():
    if not current_user.is_librarian():
        return "Unauthorized", 403

    if request.method == "POST":
        title = request.form.get("title")
        author_name = request.form.get("author")
        isbn = request.form.get("isbn")

        # Create new book
        new_book = Book(title=title, isbn=isbn)

        # Find or create author
        from app.models.author import Author
        author = Author.query.filter_by(name=author_name).first()
        if not author:
            author = Author(name=author_name)
            db.session.add(author)

        # Link book to author
        new_book.authors.append(author)

        db.session.add(new_book)
        db.session.commit()

        log_action(current_user.id, f"Added new book: {title} by {author_name}")
        flash("Book added successfully!", "success")
        return redirect(url_for("librarian.manage_books"))

    return render_template("librarian/add_book.html")

from flask import request

@librarian_bp.route("/edit_book/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    if not current_user.is_librarian():
        return "Unauthorized", 403

    from app.models.author import Author
    book = Book.query.get_or_404(book_id)

    if request.method == "POST":
        book.title = request.form.get("title")
        book.isbn = request.form.get("isbn")

        # Clear existing authors
        book.authors.clear()

        # Add new authors from comma-separated input
        author_names = request.form.get("authors", "").split(",")
        for name in [n.strip() for n in author_names if n.strip()]:
            author = Author.query.filter_by(name=name).first()
            if not author:
                author = Author(name=name)
                db.session.add(author)
            book.authors.append(author)

        db.session.commit()
        log_action(current_user.id, f"Edited book ID={book.id}")
        flash("Book updated successfully!", "success")
        return redirect(url_for("librarian.manage_books"))

    return render_template("librarian/edit_book.html", book=book)



@librarian_bp.route("/delete_book/<int:book_id>", methods=["POST", "GET"])
@login_required
def delete_book(book_id):
    if not current_user.is_librarian():
        return "Unauthorized", 403

    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()

    log_action(current_user.id, f"Deleted book ID={book.id}")
    flash("Book deleted successfully!", "danger")
    return redirect(url_for("librarian.manage_books"))
