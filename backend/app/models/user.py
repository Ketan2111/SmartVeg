"""User account model."""
from datetime import datetime

from app.database.session import MongoModel
from app.models.enums import UserRole


class User(MongoModel):
    __collection__ = "users"
    __fields__ = (
        "id",
        "name",
        "email",
        "phone",
        "password_hash",
        "role",
        "is_active",
        "is_verified",
        "created_at",
        "firebase_uid",
    )
    __defaults__ = {
        "is_active": True,
        "is_verified": True,
        "created_at": datetime.utcnow,
        "firebase_uid": None,
    }
    __enums__ = {"role": UserRole}
    __relations__ = {
        "distributor": ("Distributor", "id", "user_id", False),
        "driver": ("Driver", "id", "user_id", False),
        "notifications": ("Notification", "id", "user_id", True),
    }
