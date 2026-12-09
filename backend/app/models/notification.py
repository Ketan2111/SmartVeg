"""Notification model."""
from datetime import datetime

from app.database.session import MongoModel
from app.models.enums import NotificationType


class Notification(MongoModel):
    __collection__ = "notifications"
    __fields__ = ("id", "user_id", "message", "notification_type", "link", "is_read", "created_at")
    __defaults__ = {
        "notification_type": NotificationType.INFO,
        "is_read": False,
        "created_at": datetime.utcnow,
    }
    __enums__ = {"notification_type": NotificationType}
    __relations__ = {"user": ("User", "user_id", "id", False)}
