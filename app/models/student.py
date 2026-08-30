from app import db
from app.models.user import User
from datetime import datetime

class Student(User):
    __tablename__ = "students"

    # Inherit from User
    id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)

    # Relationships
    reservations = db.relationship(
        "Reservation",
        back_populates="student",   # ✅ explicit link to Reservation.student
        lazy=True,
        cascade="all, delete-orphan"
    )
    issues = db.relationship(
        "Issue",
        back_populates="student",   # ✅ explicit link to Issue.student
        lazy=True,
        cascade="all, delete-orphan"
    )
    payments = db.relationship(
        "Payment",
        back_populates="student",   # ✅ explicit link to Payment.student
        lazy=True,
        cascade="all, delete-orphan"
    )

    # Extra fields specific to students
    enrollment_number = db.Column(db.String(50), unique=True, nullable=True)
    course = db.Column(db.String(100), nullable=True)
    year = db.Column(db.Integer, nullable=True)

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __mapper_args__ = {
        "polymorphic_identity": "student",   # ✅ ensures SQLAlchemy knows this is the Student subclass
    }

    def __repr__(self):
        return (
            f"<Student id={self.id} username={self.username} "
            f"enrollment={self.enrollment_number} course={self.course} year={self.year}>"
        )

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "username": self.username,
            "enrollment_number": self.enrollment_number,
            "course": self.course,
            "year": self.year,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
