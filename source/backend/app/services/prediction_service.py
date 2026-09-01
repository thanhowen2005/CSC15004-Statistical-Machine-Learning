from __future__ import annotations

import io
from datetime import datetime, timezone
from typing import Any

from PIL import Image

from app.repositories.prediction_repository import PredictionRepository
from app.services.cloudinary_service import upload_image
from app.services.model_service import get_model
from app.services.ppe_service import analyze_ppe, normalize_label


class PredictionService:
    def __init__(self, repository: PredictionRepository) -> None:
        self.repository = repository

    def predict_and_save(
        self,
        image_bytes: bytes,
        filename: str | None,
        content_type: str | None,
        person_id: str | None,
    ) -> dict[str, Any]:
        cloudinary_asset = upload_image(image_bytes, filename)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        result = get_model()(image)[0]

        detections: list[dict[str, Any]] = []
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = [float(value) for value in box.xyxy[0].tolist()]
            label = result.names[class_id]

            detections.append(
                {
                    "label": label,
                    "normalizedLabel": normalize_label(label),
                    "confidence": round(confidence, 4),
                    "box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                }
            )

        now = datetime.now(timezone.utc)
        record = {
            "personId": person_id or f"VIS-{int(now.timestamp())}",
            "filename": filename,
            "contentType": content_type,
            "createdAt": now.isoformat(),
            **cloudinary_asset,
            "detections": detections,
            **analyze_ppe(detections),
        }

        return self.repository.insert(record)

