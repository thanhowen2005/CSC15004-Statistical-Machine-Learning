from __future__ import annotations

import os
from typing import Any

from fastapi import HTTPException

from app.core.config import BACKEND_DIR, settings


os.environ.setdefault("YOLO_CONFIG_DIR", str(BACKEND_DIR / ".yolo"))

_model: Any | None = None


def get_model() -> Any:
    global _model
    if _model is None:
        if not settings.model_path.exists():
            raise HTTPException(status_code=500, detail=f"Model not found: {settings.model_path}")
        try:
            from ultralytics import YOLO
        except ModuleNotFoundError as exc:
            raise HTTPException(
                status_code=500,
                detail="Missing dependency: install backend requirements to enable YOLO prediction.",
            ) from exc
        _model = YOLO(str(settings.model_path))
    return _model
