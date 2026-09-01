from __future__ import annotations

from typing import Any

from pymongo import DESCENDING
from pymongo.collection import Collection


def serialize_record(record: dict[str, Any]) -> dict[str, Any]:
    serialized = {**record}
    serialized["id"] = str(serialized.pop("_id"))
    return serialized


class PredictionRepository:
    def __init__(self, collection: Collection) -> None:
        self.collection = collection

    def insert(self, record: dict[str, Any]) -> dict[str, Any]:
        inserted = self.collection.insert_one(record)
        return serialize_record(record)

    def count(self, filters: dict[str, Any] | None = None) -> int:
        return self.collection.count_documents(filters or {})

    def list_recent(
        self,
        page: int,
        limit: int,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        skip = (page - 1) * limit
        records = (
            self.collection.find(filters or {})
            .sort("createdAt", DESCENDING)
            .skip(skip)
            .limit(limit)
        )
        return [serialize_record(record) for record in records]
