"""Short-lived email verification challenges."""
from datetime import datetime

from app.database.session import MongoModel


class EmailVerification(MongoModel):
    __collection__ = "email_verifications"
    __id_field__ = "user_id"
    __fields__ = ("user_id", "code_hash", "expires_at", "requested_at", "attempts")
    __defaults__ = {"requested_at": datetime.utcnow, "attempts": 0}
