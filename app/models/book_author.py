from app import db
from datetime import datetime

# Association table for many-to-many relationship between Book and Author
book_author = db.Table(
    "book_author",
    db.Column("book_id", db.Integer, db.ForeignKey("books.id"), primary_key=True),
    db.Column("author_id", db.Integer, db.ForeignKey("authors.id"), primary_key=True),
    # Optional audit field to track when the association was created
    db.Column("created_at", db.DateTime, default=datetime.utcnow, nullable=False)
)
