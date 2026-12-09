"""Batch model - groups several waste requests collected in a single trip."""
from datetime import datetime

from app.database.session import MongoModel
from app.models.enums import BatchStatus


class Batch(MongoModel):
    __collection__ = "batches"
    __fields__ = ("id", "batch_number", "vehicle_id", "facility_id", "total_estimated_weight", "actual_weight", "status", "created_at")
    __defaults__ = {
        "total_estimated_weight": 0,
        "status": BatchStatus.OPEN,
        "created_at": datetime.utcnow,
    }
    __enums__ = {"status": BatchStatus}
    __relations__ = {
        "vehicle": ("Vehicle", "vehicle_id", "id", False),
        "facility": ("Facility", "facility_id", "id", False),
        "collections": ("Collection", "id", "batch_id", True),
        "processing_records": ("ProcessingRecord", "id", "batch_id", True),
    }
