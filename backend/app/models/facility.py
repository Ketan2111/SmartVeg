"""Processing facility model."""
from app.database.session import MongoModel
from app.models.enums import FacilityType


class Facility(MongoModel):
    __collection__ = "facilities"
    __fields__ = ("id", "name", "facility_type", "capacity", "address", "latitude", "longitude")
    __enums__ = {"facility_type": FacilityType}
    __relations__ = {
        "batches": ("Batch", "id", "facility_id", True),
        "processing_records": ("ProcessingRecord", "id", "facility_id", True),
    }
