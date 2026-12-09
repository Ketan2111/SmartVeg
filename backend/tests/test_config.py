import pytest
from pydantic import ValidationError

from app.core.config import Settings


def _preview_settings(**overrides):
    values = {
        "ENVIRONMENT": "preview",
        "MONGODB_URL": "mongodb+srv://cluster.example.mongodb.net/",
        "MONGODB_DATABASE": "smartveg_preview",
        "JWT_SECRET_KEY": "preview-test-secret",
        "CORS_ORIGINS": ["https://smartveg.vercel.app"],
        "CORS_ORIGIN_REGEX": r"^https://smartveg-frontend.*\.vercel\.app$",
        "STORAGE_BACKEND": "cloudinary",
    }
    values.update(overrides)
    return Settings(**values)


def test_preview_requires_remote_mongodb():
    with pytest.raises(ValidationError, match="MONGODB_URL must point to remote MongoDB"):
        _preview_settings(MONGODB_URL="mongodb://localhost:27017/smartveg")


def test_preview_accepts_remote_mongodb_and_deployed_origins():
    settings = _preview_settings()

    assert settings.MONGODB_DATABASE == "smartveg_preview"
    assert settings.CORS_ORIGINS == ["https://smartveg.vercel.app"]
