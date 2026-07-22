from app import db
from datetime import datetime

class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)

    # Foreign keys
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)

    # Reservation details
    reserved_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    expiry_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(
        db.String(20),
        default="pending",
        nullable=False
    )  # pending, approved, denied, cancelled

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student = db.relationship("Student", back_populates="reservations")
    book = db.relationship("Book", back_populates="reservations")

    # Helper methods
    def approve(self):
        """Mark reservation as approved."""
        self.status = "approved"

    def deny(self):
        """Mark reservation as denied."""
        self.status = "denied"

    def cancel(self):
        """Cancel reservation."""
        self.status = "cancelled"

    def is_expired(self) -> bool:
        """Check if reservation has expired."""
        return self.expiry_date is not None and datetime.utcnow() > self.expiry_date

    def __repr__(self):
        return (
            f"<Reservation id={self.id} student={self.student_id} "
            f"book={self.book_id} status={self.status}>"
        )

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "student_id": self.student_id,
            "book_id": self.book_id,
            "reserved_at": self.reserved_at.isoformat() if self.reserved_at else None,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
