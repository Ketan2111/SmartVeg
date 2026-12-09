"""Waste request model - the entry point of the waste lifecycle."""
from datetime import datetime

from app.database.session import MongoModel
from app.models.enums import RequestStatus, WasteCondition


class WasteRequest(MongoModel):
    __collection__ = "waste_requests"
    __fields__ = ("id", "request_number", "distributor_id", "vegetable_type", "estimated_weight", "condition", "image_url", "ai_classification", "ai_condition", "ai_confidence", "ai_is_demo", "notes", "latitude", "longitude", "status", "priority", "created_at")
    __defaults__ = {
        "ai_is_demo": False,
        "status": RequestStatus.SUBMITTED,
        "priority": "normal",
        "created_at": datetime.utcnow,
    }
    __enums__ = {"condition": WasteCondition, "status": RequestStatus}
    __relations__ = {
        "distributor": ("Distributor", "distributor_id", "id", False),
        "collections": ("Collection", "id", "request_id", True),
        "history": ("RequestStatusHistory", "id", "request_id", True),
    }
