from app import db
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    # Role can be: "student", "librarian", "admin"
    role = db.Column(db.String(20), nullable=False, default="student")

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    activity_logs = db.relationship(
        "ActivityLog",
        back_populates="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # Polymorphic inheritance setup
    __mapper_args__ = {
        "polymorphic_on": role,
        "polymorphic_identity": "user",
    }

    # Password helpers
    def set_password(self, password: str):
        """Hashes and stores the password securely."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verifies the password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    # Role helpers
    def is_admin(self) -> bool:
        return self.role == "admin"

    def is_librarian(self) -> bool:
        return self.role == "librarian"

    def is_student(self) -> bool:
        return self.role == "student"

    def __repr__(self):
        return f"<User id={self.id} username={self.username} role={self.role}>"

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
