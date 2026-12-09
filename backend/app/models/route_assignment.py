"""Route assignment model - optimized collection route for a vehicle/day."""
from datetime import datetime

from app.database.session import MongoModel


class RouteAssignment(MongoModel):
    __collection__ = "route_assignments"
    __fields__ = ("id", "vehicle_id", "driver_id", "assigned_date", "route_sequence", "total_distance_m", "estimated_duration_s", "total_estimated_weight", "is_simulated", "route_status", "created_at")
    __defaults__ = {
        "route_sequence": list,
        "is_simulated": False,
        "route_status": "planned",
        "created_at": datetime.utcnow,
    }
    __dates__ = {"assigned_date"}
    __relations__ = {"vehicle": ("Vehicle", "vehicle_id", "id", False)}
