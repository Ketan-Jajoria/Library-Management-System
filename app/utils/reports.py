from datetime import datetime
from sqlalchemy import func
from app.models import Book, Reservation, Issue, ActivityLog, Student
from app import db

def generate_usage_report():
    """Generate a summary report of library usage with counts and analytics."""

    # Basic counts
    total_books = Book.query.count()
    total_reservations = Reservation.query.count()
    total_logs = ActivityLog.query.count()
    total_students = Student.query.count()

    # Active borrowings (not returned yet)
    active_borrowings = Issue.query.filter(Issue.returned_at.is_(None)).count()

    # Overdue borrowings
    overdue_borrowings = Issue.query.filter(
        Issue.due_date < datetime.utcnow(),
        Issue.returned_at.is_(None)
    ).count()

    # Monthly borrowings (grouped by month)
    monthly_borrowings = (
        db.session.query(func.strftime("%Y-%m", Issue.issued_at), func.count(Issue.id))
        .group_by(func.strftime("%Y-%m", Issue.issued_at))
        .order_by(func.strftime("%Y-%m", Issue.issued_at))
        .all()
    )
    monthly_data = {month: count for month, count in monthly_borrowings}

    # Category distribution
    category_distribution = (
        db.session.query(Book.category, func.count(Book.id))
        .group_by(Book.category)
        .all()
    )
    category_data = {category: count for category, count in category_distribution}

    # Recent activity logs (last 10)
    recent_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(10).all()

    report = {
        "total_books": total_books,
        "total_reservations": total_reservations,
        "total_logs": total_logs,
        "total_students": total_students,
        "active_borrowings": active_borrowings,
        "overdue_borrowings": overdue_borrowings,
        "monthly_data": monthly_data,
        "category_data": category_data,
        "recent_logs": recent_logs,
    }
    return report
