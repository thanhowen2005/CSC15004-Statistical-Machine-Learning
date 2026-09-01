from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.core.config import settings


router = APIRouter()


@router.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "database": settings.mongo_db,
        "collection": settings.mongo_collection,
        "modelPath": str(settings.model_path),
        "modelExists": settings.model_path.exists(),
        "cloudinaryCloudName": settings.cloudinary_cloud_name,
        "cloudinaryConfigured": settings.is_cloudinary_configured,
        "frontendOrigins": settings.cors_origins,
    }

