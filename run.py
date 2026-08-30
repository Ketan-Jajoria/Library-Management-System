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

    # -------------------
    # 🔹 Predefined Admins
    # -------------------
    predefined_admins = [
        {"username": "admin1", "email": "admin1@library.com", "password": "admin123"},
        {"username": "admin2", "email": "admin2@library.com", "password": "admin123"},
    ]

    for admin_data in predefined_admins:
        existing_admin = Admin.query.filter_by(username=admin_data["username"]).first()
        if not existing_admin:
            admin = Admin(
                username=admin_data["username"],
                email=admin_data["email"],
                role="admin"
            )
            admin.set_password(admin_data["password"])
            db.session.add(admin)

    # -------------------
    # 🔹 Predefined Librarians
    # -------------------
    predefined_librarians = [
        {"username": "librarian1", "email": "lib1@library.com", "password": "lib123"},
        {"username": "librarian2", "email": "lib2@library.com", "password": "lib123"},
    ]

    for librarian_data in predefined_librarians:
        existing_lib = Librarian.query.filter_by(username=librarian_data["username"]).first()
        if not existing_lib:
            librarian = Librarian(
                username=librarian_data["username"],
                email=librarian_data["email"],
                role="librarian"
            )
            librarian.set_password(librarian_data["password"])
            db.session.add(librarian)

    db.session.commit()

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
    app.run(
        host="0.0.0.0",  # ✅ allows external access if deployed
        port=int(os.environ.get("PORT", 5000)),  # ✅ configurable port
        debug=(config_name == "development")
    )
