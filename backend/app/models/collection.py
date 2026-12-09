"""Collection model - the pickup of one request within a batch."""
from app.database.session import MongoModel
from app.models.enums import CollectionStatus


class Collection(MongoModel):
    __collection__ = "collections"
    __fields__ = ("id", "request_id", "batch_id", "vehicle_id", "driver_id", "actual_weight", "status", "proof_url", "notes", "pickup_time", "delivery_time")
    __defaults__ = {"status": CollectionStatus.PENDING}
    __enums__ = {"status": CollectionStatus}
    __relations__ = {
        "request": ("WasteRequest", "request_id", "id", False),
        "batch": ("Batch", "batch_id", "id", False),
    }
