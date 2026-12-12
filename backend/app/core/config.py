import os
import secrets
from pathlib import Path
from typing import List


BACKEND_DIR = Path(__file__).resolve().parents[2]


def normalize_database_url(raw_url: str) -> str:
    url = raw_url.strip()
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://") and not url.startswith("postgresql+"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def _default_sqlite_url() -> str:
    db_path = (BACKEND_DIR / "inspections.db").as_posix()
    return f"sqlite:///{db_path}"


def _resolve_model_dir(data_dir: Path) -> Path:
    explicit = os.getenv("PANOPTES_MODEL_DIR", "").strip()
    if explicit:
        return Path(explicit).resolve()
    local_models = BACKEND_DIR / "models"
    if (local_models / "craft_mlt_25k.pth").exists():
        return local_models.resolve()
    return (data_dir / "models").resolve()


def _parse_cors_origins() -> List[str]:
    raw = os.getenv(
        "PANOPTES_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    origins = [item.strip().rstrip("/") for item in raw.split(",") if item.strip()]
    return origins or ["http://127.0.0.1:3000"]


def _resolve_auth_secret() -> str:
    secret = os.getenv("PANOPTES_AUTH_SECRET", "").strip()
    if secret:
        return secret
    env_mode = os.getenv("PANOPTES_ENV", os.getenv("RAILWAY_ENVIRONMENT", "")).lower()
    if env_mode in {"production", "prod"}:
        raise RuntimeError(
            "PANOPTES_AUTH_SECRET must be set in production environments."
        )
    # Ephemeral per-process fallback for local dev/testing when not configured
    return secrets.token_hex(32)


class Settings:
    def __init__(self) -> None:
        self.backend_dir: Path = BACKEND_DIR
        self.data_dir: Path = Path(
            os.getenv("PANOPTES_DATA_DIR", str(BACKEND_DIR))
        ).resolve()
        self.upload_dir: Path = (self.data_dir / "uploads").resolve()
        self.report_dir: Path = (self.data_dir / "reports").resolve()
        self.temp_dir: Path = (self.data_dir / "tmp").resolve()
        self.model_dir: Path = _resolve_model_dir(self.data_dir)
        self.preset_dir: Path = (BACKEND_DIR / "presets").resolve()

        self.database_url: str = normalize_database_url(
            os.getenv("DATABASE_URL", _default_sqlite_url())
        )
        self.cors_origins: List[str] = _parse_cors_origins()
        self.auth_secret: str = _resolve_auth_secret()
        self.token_ttl_seconds: int = int(
            os.getenv("PANOPTES_TOKEN_TTL_SECONDS", "86400")
        )
        self.max_upload_bytes: int = int(
            os.getenv("PANOPTES_MAX_UPLOAD_BYTES", str(10 * 1024 * 1024))
        )
        self.ocr_timeout_seconds: int = int(
            os.getenv("PANOPTES_OCR_TIMEOUT_SECONDS", "60")
        )


settings = Settings()
