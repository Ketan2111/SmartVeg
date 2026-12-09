"""Status history model - full audit trail of request status changes."""
from datetime import datetime

from app.database.session import MongoModel
from app.models.enums import RequestStatus


class RequestStatusHistory(MongoModel):
    __collection__ = "request_status_history"
    __fields__ = ("id", "request_id", "previous_status", "new_status", "changed_by_user_id", "notes", "timestamp")
    __defaults__ = {"timestamp": datetime.utcnow}
    __enums__ = {"previous_status": RequestStatus, "new_status": RequestStatus}
    __relations__ = {"request": ("WasteRequest", "request_id", "id", False)}
