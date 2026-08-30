from app import db
from datetime import datetime, timedelta

class Issue(db.Model):
    __tablename__ = "issues"

    id = db.Column(db.Integer, primary_key=True)

    # Foreign keys
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)

    # Circulation details
    issued_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime, nullable=True)

    # Fine tracking
    fine = db.Column(db.Float, default=0.0)

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student = db.relationship("Student", back_populates="issues")
    book = db.relationship("Book", back_populates="issues")

    # Helper methods
    def mark_returned(self, daily_rate: float = 10.0):
        """Mark the book as returned and calculate fine if overdue."""
        self.returned_at = datetime.utcnow()
        if self.returned_at > self.due_date:
            days_overdue = (self.returned_at - self.due_date).days
            self.fine = days_overdue * daily_rate

    def extend_due_date(self, extra_days: int):
        """Extend the due date by given number of days."""
        self.due_date += timedelta(days=extra_days)

    def is_overdue(self) -> bool:
        """Check if the issue is overdue."""
        return self.returned_at is None and datetime.utcnow() > self.due_date

    def __repr__(self):
        return (
            f"<Issue id={self.id} student={self.student_id} "
            f"book={self.book_id} due={self.due_date} fine={self.fine}>"
        )

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "student_id": self.student_id,
            "book_id": self.book_id,
            "issued_at": self.issued_at.isoformat() if self.issued_at else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "returned_at": self.returned_at.isoformat() if self.returned_at else None,
            "fine": self.fine,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
