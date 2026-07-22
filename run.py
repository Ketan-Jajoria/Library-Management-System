import os
from app import create_app, db
from app.models import (
    User,
    Student,
    Librarian,
    Admin,
    Book,
    Author,
    Reservation,
    ActivityLog
)

# Pick config from environment variable (default: development)
config_name = os.environ.get("FLASK_ENV") or "development"

# Create the Flask app using the factory
app = create_app(config_name)

# ✅ Ensure tables exist (only for first run, migrations recommended later)
with app.app_context():
    db.create_all()

# Provide shell context for interactive debugging
@app.shell_context_processor
def make_shell_context():
    return {
        "db": db,
        "User": User,
        "Student": Student,
        "Librarian": Librarian,
        "Admin": Admin,
        "Book": Book,
        "Author": Author,
        "Reservation": Reservation,
        "ActivityLog": ActivityLog,
    }

if __name__ == "__main__":
    # Run the app with environment‑specific debug setting
    app.run(debug=(config_name == "development"))
