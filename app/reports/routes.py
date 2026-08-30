from flask import Blueprint, render_template
from datetime import datetime
from sqlalchemy import func
from app.models import Book, Reservation, Issue, ActivityLog, Student, Payment
from app import db

reports_bp = Blueprint("reports", __name__)

@reports_bp.route("/")
def reports():
    # 📊 Summary counts
    total_books = Book.query.count()
    total_students = Student.query.count()
    borrowed_books = Issue.query.filter(Issue.returned_at.is_(None)).count()
    overdue_books = Issue.query.filter(
        Issue.due_date < datetime.utcnow(),
        Issue.returned_at.is_(None)
    ).count()

    # 💰 Payment stats
    total_payments = Payment.query.count()
    completed_payments = Payment.query.filter_by(status="completed").count()
    pending_payments = Payment.query.filter_by(status="pending").count()

    # 📈 Monthly borrowings (grouped by month)
    monthly_borrowings = (
        db.session.query(func.strftime("%Y-%m", Issue.issued_at), func.count(Issue.id))
        .group_by(func.strftime("%Y-%m", Issue.issued_at))
        .order_by(func.strftime("%Y-%m", Issue.issued_at))
        .all()
    )
    months = [month for month, _ in monthly_borrowings]
    borrowings_data = [count for _, count in monthly_borrowings]

    # 📚 Category distribution
    category_distribution = (
        db.session.query(Book.category, func.count(Book.id))
        .group_by(Book.category)
        .all()
    )
    categories = [category for category, _ in category_distribution]
    category_data = [count for _, count in category_distribution]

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
        total_payments=total_payments,
        completed_payments=completed_payments,
        pending_payments=pending_payments,
        activity_logs=activity_logs
    )
