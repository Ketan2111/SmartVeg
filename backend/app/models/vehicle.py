"""Vehicle model."""
from app.database.session import MongoModel
from app.models.enums import VehicleStatus


class Vehicle(MongoModel):
    __collection__ = "vehicles"
    __fields__ = ("id", "registration_number", "capacity_kg", "availability_status", "current_load_kg")
    __defaults__ = {
        "availability_status": VehicleStatus.AVAILABLE,
        "current_load_kg": 0,
    }
    __enums__ = {"availability_status": VehicleStatus}
    __relations__ = {
        "driver": ("Driver", "id", "vehicle_id", False),
        "batches": ("Batch", "id", "vehicle_id", True),
        "route_assignments": ("RouteAssignment", "id", "vehicle_id", True),
    }
