from datetime import datetime
from app import db

class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    # ✅ Use back_populates to match User.activity_logs
    user = db.relationship("User", back_populates="activity_logs")

    def __init__(self, user_id, action):
        self.user_id = user_id
        self.action = action

    def __repr__(self):
        return (
            f"<ActivityLog id={self.id} user={self.user_id} "
            f"action={self.action} time={self.timestamp}>"
        )

    def to_dict(self):
        """Return dictionary representation for API responses"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "action": self.action,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }


# -------------------
# 🔹 Utility Function
# -------------------
def log_action(user_id, action):
    """
    Record an activity log entry.

    Args:
        user_id (int): ID of the user performing the action
        action (str): Description of the action

    Returns:
        ActivityLog: The created log object
    """
    new_log = ActivityLog(user_id=user_id, action=action)
    db.session.add(new_log)
    db.session.commit()
    return new_log
