"""Driver model linking a user account to a vehicle."""
from app.database.session import MongoModel


class Driver(MongoModel):
    __collection__ = "drivers"
    __fields__ = ("id", "user_id", "vehicle_id")
    __relations__ = {
        "user": ("User", "user_id", "id", False),
        "vehicle": ("Vehicle", "vehicle_id", "id", False),
    }
