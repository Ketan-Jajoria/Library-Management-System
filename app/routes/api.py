from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import Book, Author, User, Reservation, ActivityLog
from app.models.activity_log import log_action   # ✅ Import helper

api_bp = Blueprint("api", __name__, url_prefix="/api")

# -------------------
# 🔐 Role-based decorator
# -------------------
def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def decorated_view(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Authentication required"}), 401
            if current_user.role not in roles:
                return jsonify({"error": "Permission denied"}), 403
            return fn(*args, **kwargs)
        return decorated_view
    return wrapper

# -------------------
# ✅ Health check
# -------------------
@api_bp.route("/status", methods=["GET"])
def status():
    return jsonify({"message": "API is working", "status": "ok"}), 200

# -------------------
# 📚 BOOK ENDPOINTS
# -------------------
@api_bp.route("/books", methods=["GET"])
def get_books():
    books = Book.query.all()
    return jsonify([b.to_dict() for b in books])

@api_bp.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = Book.query.get_or_404(book_id)
    return jsonify(book.to_dict())

@api_bp.route("/books", methods=["POST"])
@login_required
@role_required("librarian", "admin")
def add_book():
    data = request.get_json()
    if not data or "title" not in data:
        return jsonify({"error": "Invalid data"}), 400
    new_book = Book(title=data["title"])
    db.session.add(new_book)
    db.session.commit()
    log_action(current_user.id, f"Added book '{new_book.title}'")
    return jsonify({"message": "Book added", "id": new_book.id}), 201

@api_bp.route("/books/<int:book_id>", methods=["PUT"])
@login_required
@role_required("librarian", "admin")
def update_book(book_id):
    book = Book.query.get_or_404(book_id)
    data = request.get_json()
    book.title = data.get("title", book.title)
    db.session.commit()
    log_action(current_user.id, f"Updated book '{book.title}'")
    return jsonify({"message": "Book updated", "id": book.id})

@api_bp.route("/books/<int:book_id>", methods=["DELETE"])
@login_required
@role_required("librarian", "admin")
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    log_action(current_user.id, f"Deleted book '{book.title}'")
    return jsonify({"message": "Book deleted"})

# -------------------
# ✍️ AUTHOR ENDPOINTS
# -------------------
@api_bp.route("/authors", methods=["GET"])
def get_authors():
    authors = Author.query.all()
    return jsonify([a.to_dict() for a in authors])

@api_bp.route("/authors", methods=["POST"])
@login_required
@role_required("librarian", "admin")
def add_author():
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "Invalid data"}), 400
    new_author = Author(name=data["name"])
    db.session.add(new_author)
    db.session.commit()
    log_action(current_user.id, f"Added author '{new_author.name}'")
    return jsonify({"message": "Author added", "id": new_author.id}), 201

@api_bp.route("/authors/<int:author_id>", methods=["PUT"])
@login_required
@role_required("librarian", "admin")
def update_author(author_id):
    author = Author.query.get_or_404(author_id)
    data = request.get_json()
    author.name = data.get("name", author.name)
    db.session.commit()
    log_action(current_user.id, f"Updated author '{author.name}'")
    return jsonify({"message": "Author updated", "id": author.id})

@api_bp.route("/authors/<int:author_id>", methods=["DELETE"])
@login_required
@role_required("librarian", "admin")
def delete_author(author_id):
    author = Author.query.get_or_404(author_id)
    db.session.delete(author)
    db.session.commit()
    log_action(current_user.id, f"Deleted author '{author.name}'")
    return jsonify({"message": "Author deleted"})

# -------------------
# 👤 USER ENDPOINTS
# -------------------
@api_bp.route("/users", methods=["GET"])
@login_required
@role_required("admin")
def get_users():
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

@api_bp.route("/users/<int:user_id>", methods=["GET"])
@login_required
@role_required("admin")
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@api_bp.route("/users/<int:user_id>", methods=["PUT"])
@login_required
@role_required("admin")
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    user.username = data.get("username", user.username)
    user.role = data.get("role", user.role)
    db.session.commit()
    log_action(current_user.id, f"Updated user '{user.username}' role={user.role}")
    return jsonify({"message": "User updated", "id": user.id})

@api_bp.route("/users/<int:user_id>", methods=["DELETE"])
@login_required
@role_required("admin")
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    log_action(current_user.id, f"Deleted user '{user.username}'")
    return jsonify({"message": "User deleted"})

# -------------------
# 📖 RESERVATION ENDPOINTS
# -------------------
@api_bp.route("/reservations", methods=["GET"])
@login_required
@role_required("librarian", "admin")
def get_reservations():
    reservations = Reservation.query.all()
    return jsonify([r.to_dict() for r in reservations])

@api_bp.route("/reservations", methods=["POST"])
@login_required
@role_required("student")
def add_reservation():
    data = request.get_json()
    if not data or "book_id" not in data:
        return jsonify({"error": "Invalid data"}), 400
    new_reservation = Reservation(student_id=current_user.id, book_id=data["book_id"], status="pending")
    db.session.add(new_reservation)
    db.session.commit()
    log_action(current_user.id, f"Reserved book ID={new_reservation.book_id}")
    return jsonify({"message": "Reservation created", "id": new_reservation.id}), 201

@api_bp.route("/reservations/<int:reservation_id>", methods=["PUT"])
@login_required
@role_required("librarian", "admin")
def update_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    data = request.get_json()
    reservation.status = data.get("status", reservation.status)
    db.session.commit()
    log_action(current_user.id, f"Updated reservation ID={reservation.id} status={reservation.status}")
    return jsonify({"message": "Reservation updated", "id": reservation.id})

@api_bp.route("/reservations/<int:reservation_id>", methods=["DELETE"])
@login_required
@role_required("librarian", "admin")
def delete_reservation(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    db.session.delete(reservation)
    db.session.commit()
    log_action(current_user.id, f"Deleted reservation ID={reservation.id}")
    return jsonify({"message": "Reservation deleted"})

# -------------------
# 📝 ACTIVITY LOG ENDPOINTS
# -------------------
@api_bp.route("/activity_logs", methods=["GET"])
@login_required
@role_required("admin")
def get_activity_logs():
    logs = ActivityLog.query.all()
    return jsonify([log.to_dict() for log in logs])

@api_bp.route("/activity_logs", methods=["POST"])
@login_required
@role_required("admin", "librarian")
def add_activity_log():
    data = request.get_json()
    if not data or "user_id" not in data or "action" not in data:
        return jsonify({"error": "Invalid data"}), 400
    new_log = ActivityLog(user_id=data["user_id"], action=data["action"])
    db.session.add(new_log)
    db.session.commit()
    log_action(current_user.id, f"Manually added activity log for user_id={data['user_id']}")
    return jsonify({"message": "Activity log added", "id": new_log.id}), 201

@api_bp.route("/activity_logs/<int:log_id>", methods=["DELETE"])
@login_required
@role_required("admin")
def delete_activity_log(log_id):
    log = ActivityLog.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    log_action(current_user.id, f"Deleted activity log ID={log.id}")
    return jsonify({"message": "Activity log deleted"})
