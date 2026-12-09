"""Audit log model - records important actions performed by users."""
from datetime import datetime

from app.database.session import MongoModel


class AuditLog(MongoModel):
    __collection__ = "audit_logs"
    __fields__ = ("id", "actor_user_id", "entity_type", "entity_id", "action", "details", "timestamp")
    __defaults__ = {"timestamp": datetime.utcnow}
