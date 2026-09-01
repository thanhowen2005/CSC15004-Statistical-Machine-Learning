from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BACKEND_DIR / ".env"

load_dotenv(ENV_PATH)


def _resolve_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (BACKEND_DIR / path).resolve()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "PPE Gate API")
    environment: str = os.getenv("ENVIRONMENT", "development")
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    frontend_urls: str = os.getenv(
        "FRONTEND_URLS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    mongo_uri: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    mongo_db: str = os.getenv("MONGO_DB", "htk")
    mongo_collection: str = os.getenv("MONGO_COLLECTION", "tracking")
    model_path: Path = _resolve_path(os.getenv("MODEL_PATH", "../model/best.pt"))
    cloudinary_url: str | None = os.getenv("CLOUDINARY_URL")
    cloudinary_cloud_name: str | None = os.getenv("CLOUDINARY_CLOUD_NAME")
    cloudinary_api_key: str | None = os.getenv("CLOUDINARY_API_KEY")
    cloudinary_api_secret: str | None = os.getenv("CLOUDINARY_API_SECRET")
    cloudinary_folder: str = os.getenv("CLOUDINARY_FOLDER", "htk/tracking")

    @property
    def cors_origins(self) -> list[str]:
        urls = _split_csv(self.frontend_urls)
        if self.frontend_url and self.frontend_url not in urls:
            urls.append(self.frontend_url)
        return urls

    @property
    def is_cloudinary_configured(self) -> bool:
        return bool(
            self.cloudinary_url
            or (
                self.cloudinary_cloud_name
                and self.cloudinary_api_key
                and self.cloudinary_api_secret
            )
        )


settings = Settings()
