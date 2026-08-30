from app import db
from app.models.user import User
from datetime import datetime

class Admin(User):
    __tablename__ = "admins"

    # Inherit from User
    id = db.Column(db.Integer, db.ForeignKey("users.id"), primary_key=True)

    # Extra fields specific to admins
    employee_id = db.Column(db.String(50), unique=True, nullable=True)
    designation = db.Column(db.String(100), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __mapper_args__ = {
        "polymorphic_identity": "admin",   # ✅ ensures SQLAlchemy knows this is the Admin subclass
    }

    def __repr__(self):
        return (
            f"<Admin id={self.id} username={self.username} "
            f"employee_id={self.employee_id} designation={self.designation}>"
        )

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "username": self.username,
            "employee_id": self.employee_id,
            "designation": self.designation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
