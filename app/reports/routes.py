from flask import Blueprint, render_template
from datetime import datetime
from app.models import Book, Reservation, Issue, ActivityLog, Student
from app import db

reports_bp = Blueprint("reports", __name__)

@reports_bp.route("/")
def reports():
    # 📊 Summary counts
    total_books = Book.query.count()
    total_students = Student.query.count()
    borrowed_books = Issue.query.filter(Issue.returned_at.is_(None)).count()
    overdue_books = Issue.query.filter(Issue.due_date < datetime.utcnow(),
                                       Issue.returned_at.is_(None)).count()

    # 📈 Example chart data (replace with real queries later)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    borrowings_data = [12, 19, 3, 5, 8, 10]

    categories = ["Fiction", "Science", "History", "Technology", "Others"]
    category_data = [25, 15, 10, 20, 5]

    # 📝 Recent activity logs
    activity_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(10).all()

    return render_template(
        "reports.html",
        months=months,
        borrowings_data=borrowings_data,
        categories=categories,
        category_data=category_data,
        total_books=total_books,
        total_students=total_students,
        borrowed_books=borrowed_books,
        overdue_books=overdue_books,
        activity_logs=activity_logs
    )
