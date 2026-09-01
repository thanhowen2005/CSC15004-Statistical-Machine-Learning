from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException

from app.core.config import settings


def upload_image(image_bytes: bytes, filename: str | None) -> dict[str, str]:
    if not settings.is_cloudinary_configured:
        raise HTTPException(
            status_code=500,
            detail="Missing Cloudinary credentials. Set them in backend/.env.",
        )

    try:
        import cloudinary
        import cloudinary.uploader
    except ModuleNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail="Missing dependency: install backend requirements to enable Cloudinary upload.",
        ) from exc

    config_kwargs = {"secure": True}
    if settings.cloudinary_cloud_name:
        config_kwargs["cloud_name"] = settings.cloudinary_cloud_name
    if settings.cloudinary_api_key:
        config_kwargs["api_key"] = settings.cloudinary_api_key
    if settings.cloudinary_api_secret:
        config_kwargs["api_secret"] = settings.cloudinary_api_secret
    cloudinary.config(**config_kwargs)

    try:
        upload_result = cloudinary.uploader.upload(
            image_bytes,
            folder=settings.cloudinary_folder,
            resource_type="image",
            public_id=Path(filename or "ppe-upload").stem,
            unique_filename=True,
            overwrite=False,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Cloudinary upload failed: {exc}") from exc

    return {
        "imageUrl": upload_result["secure_url"],
        "cloudinaryPublicId": upload_result["public_id"],
    }
