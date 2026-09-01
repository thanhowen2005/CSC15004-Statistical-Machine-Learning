from __future__ import annotations

from pymongo import DESCENDING, MongoClient
from pymongo.collection import Collection

from app.core.config import settings


mongo_client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=3000)


def get_prediction_collection() -> Collection:
    return mongo_client[settings.mongo_db][settings.mongo_collection]


def init_database() -> None:
    mongo_client.admin.command("ping")
    get_prediction_collection().create_index([("createdAt", DESCENDING)])


def close_database() -> None:
    mongo_client.close()

