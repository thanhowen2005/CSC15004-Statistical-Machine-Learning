from __future__ import annotations

from typing import Any

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.db.mongo import get_prediction_collection
from app.repositories.prediction_repository import PredictionRepository
from app.services.prediction_service import PredictionService


router = APIRouter()


@router.post("/predict")
async def predict(file: UploadFile = File(...), person_id: str | None = None) -> dict[str, Any]:
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload an image file.")

    image_bytes = await file.read()
    repository = PredictionRepository(get_prediction_collection())
    service = PredictionService(repository)
    return service.predict_and_save(
        image_bytes=image_bytes,
        filename=file.filename,
        content_type=file.content_type,
        person_id=person_id,
    )

