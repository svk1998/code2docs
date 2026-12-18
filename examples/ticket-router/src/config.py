"""Runtime settings read from environment variables."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str
    model_path: str
    fallback_team: str
    confidence_threshold: float
    max_text_chars: int


def load_settings() -> Settings:
    """Read settings once at startup; missing required vars raise KeyError."""
    return Settings(
        database_url=os.environ["DATABASE_URL"],
        model_path=os.getenv("MODEL_PATH", "models/router.pt"),
        fallback_team=os.getenv("FALLBACK_TEAM", "general"),
        confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.5")),
        max_text_chars=int(os.getenv("MAX_TEXT_CHARS", "2000")),
    )
