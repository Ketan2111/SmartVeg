"""Distributor (vegetable seller / stall owner) model."""
from app.database.session import MongoModel


class Distributor(MongoModel):
    __collection__ = "distributors"
    __fields__ = ("id", "user_id", "market_id", "stall_number", "latitude", "longitude")
    __relations__ = {
        "user": ("User", "user_id", "id", False),
        "market": ("Market", "market_id", "id", False),
        "waste_requests": ("WasteRequest", "id", "distributor_id", True),
    }
