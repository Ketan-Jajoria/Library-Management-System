from app import db

# Core user roles
from app.models.user import User
from app.models.student import Student
from app.models.librarian import Librarian
from app.models.admin import Admin

# Library entities
from app.models.book import Book
from app.models.author import Author
from app.models.book_author import book_author  # ✅ association table
from app.models.reservation import Reservation
from app.models.issue import Issue   # ✅ Issue model
from app.models.activity_log import ActivityLog
