from .auth import auth_bp
from .student import student_bp
from .librarian import librarian_bp
from .admin import admin_bp
from .main import main_bp
from app.reports.routes import reports_bp   # ✅ Reports blueprint

# Optional: make them available when importing *
__all__ = [
    "auth_bp",
    "student_bp",
    "librarian_bp",
    "admin_bp",
    "main_bp",
    "reports_bp",
]
