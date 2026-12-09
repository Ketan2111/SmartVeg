"""Market (physical vegetable market) model."""
from app.database.session import MongoModel


class Market(MongoModel):
    __collection__ = "markets"
    __fields__ = ("id", "name", "address", "latitude", "longitude")
    __relations__ = {"distributors": ("Distributor", "id", "market_id", True)}
