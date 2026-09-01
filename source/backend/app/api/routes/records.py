from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException

from app.db.mongo import get_prediction_collection
from app.repositories.prediction_repository import PredictionRepository


router = APIRouter()


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None

    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise HTTPException(status_code=400, detail="Invalid date filter.") from error
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


@router.get("/records")
def list_records(
    page: int = 1,
    limit: int = 10,
    created_from: str | None = None,
    created_to: str | None = None,
    result: str | None = None,
) -> dict[str, Any]:
    safe_page = max(page, 1)
    safe_limit = min(max(limit, 1), 100)
    repository = PredictionRepository(get_prediction_collection())

    filters: dict[str, Any] = {}
    created_filter: dict[str, str] = {}
    start = parse_iso_datetime(created_from)
    end = parse_iso_datetime(created_to)
    if start:
        created_filter["$gte"] = start.isoformat()
    if end:
        created_filter["$lt"] = end.isoformat()

    if created_filter:
        filters["createdAt"] = created_filter
    if result == "ok":
        filters["pass"] = True
    elif result == "error":
        filters["pass"] = False
    elif result and result != "all":
        raise HTTPException(status_code=400, detail="Invalid result filter.")

    total = repository.count(filters)
    total_pages = max((total + safe_limit - 1) // safe_limit, 1)
    records = repository.list_recent(safe_page, safe_limit, filters)

    return {
        "records": records,
        "pagination": {
            "page": safe_page,
            "limit": safe_limit,
            "total": total,
            "totalPages": total_pages,
            "hasPrevious": safe_page > 1,
            "hasNext": safe_page < total_pages,
        },
    }
