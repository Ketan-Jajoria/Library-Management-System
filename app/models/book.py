from app import db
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
    )  # ✅ removed lazy="dynamic" so it's list-like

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

    def __repr__(self):
        return f"<Book id={self.id} title={self.title} isbn={self.isbn}>"

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "title": self.title,
            "isbn": self.isbn,
            "authors": [author.name for author in self.authors]
        }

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
