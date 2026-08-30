from app import db
from datetime import datetime
from app.models.book_author import book_author   # ✅ Import association table

class Author(db.Model):
    __tablename__ = "authors"

    id = db.Column(db.Integer, primary_key=True)

    # Core details
    name = db.Column(db.String(120), nullable=False)
    biography = db.Column(db.Text, nullable=True)

    # Optional metadata
    email = db.Column(db.String(120), unique=True, nullable=True)
    website = db.Column(db.String(200), nullable=True)

    # Audit fields
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Many-to-many relationship with Book
    books = db.relationship(
        "Book",
        secondary=book_author,
        back_populates="authors",
        lazy="dynamic"   # ✅ allows filtering/querying instead of always loading full list
    )

    def __repr__(self):
        return f"<Author id={self.id} name={self.name}>"

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "biography": self.biography,
            "email": self.email,
            "website": self.website,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "books": [book.title for book in self.books.all()]  # ✅ ensures proper query execution
        }

    # Helper methods
    def add_book(self, book):
        """Associate a book with this author."""
        if not self.books.filter_by(id=book.id).first():
            self.books.append(book)

    def remove_book(self, book):
        """Remove an associated book from this author."""
        if self.books.filter_by(id=book.id).first():
            self.books.remove(book)
