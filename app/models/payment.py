from datetime import datetime
from app import db

class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="pending")  # e.g., pending, completed, failed
    method = db.Column(db.String(50), nullable=True)      # e.g., cash, card, UPI
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship back to Student
    student = db.relationship("Student", back_populates="payments")

    def __repr__(self):
        return f"<Payment {self.id} - Student {self.student_id} - ₹{self.amount} ({self.status})>"
