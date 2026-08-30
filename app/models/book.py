from app import db
from datetime import datetime
from app.models.book_author import book_author   # ✅ Import association table

class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    isbn = db.Column(db.String(50), unique=True, nullable=True)  # ✅ Added ISBN

    # Many-to-many relationship with Author
    authors = db.relationship(
        "Author",
        secondary=book_author,
        back_populates="books"
    )  # ✅ list-like relationship for easier handling

    # One-to-many relationships
    reservations = db.relationship(
        "Reservation",
        back_populates="book",
        lazy=True,
        cascade="all, delete-orphan"
    )
    issues = db.relationship(
        "Issue",
        back_populates="book",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Book id={self.id} title={self.title} isbn={self.isbn}>"

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "title": self.title,
            "isbn": self.isbn,
            "authors": [author.name for author in self.authors],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    # Helper methods
    def add_author(self, author):
        """Associate an author with this book."""
        if author not in self.authors:
            self.authors.append(author)

    def remove_author(self, author):
        """Remove an associated author from this book."""
        if author in self.authors:
            self.authors.remove(author)

    def is_available(self):
        """Return True if the book is not currently issued."""
        # If there is any active issue (returned_at is None), the book is not available
        active_issue = any(issue.returned_at is None for issue in self.issues)
        return not active_issue
