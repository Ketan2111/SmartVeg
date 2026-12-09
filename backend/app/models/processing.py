"""Processing record model - facility reception and processing of a batch."""
from app.database.session import MongoModel
from app.models.enums import ProcessingMethod


class ProcessingRecord(MongoModel):
    __collection__ = "processing_records"
    __fields__ = ("id", "batch_id", "facility_id", "received_weight", "accepted_weight", "rejected_weight", "contamination_notes", "inspection_notes", "processing_method", "input_quantity", "output_quantity", "status", "received_at", "completed_at")
    __defaults__ = {"rejected_weight": 0, "status": "pending"}
    __enums__ = {"processing_method": ProcessingMethod}
    __relations__ = {
        "batch": ("Batch", "batch_id", "id", False),
        "facility": ("Facility", "facility_id", "id", False),
    }
