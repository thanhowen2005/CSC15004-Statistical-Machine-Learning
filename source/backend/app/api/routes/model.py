from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.services.model_service import get_model


router = APIRouter()


@router.get("/model/classes")
def model_classes() -> dict[str, Any]:
    loaded_model = get_model()
    return {"classes": loaded_model.names}

