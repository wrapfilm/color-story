from __future__ import annotations

import json
from pathlib import Path

from src.models.schemas import AppConfig


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
CONFIG_PATH = DATA_DIR / "app_config.json"


def load_app_config() -> AppConfig:
    if not CONFIG_PATH.exists():
        return AppConfig()

    try:
        raw_data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return AppConfig.model_validate(raw_data)
    except (json.JSONDecodeError, OSError, ValueError):
        return AppConfig()


def save_app_config(config: AppConfig) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    serialized_config = config.model_dump(mode="json")
    serialized_config["api_key"] = config.api_key.get_secret_value() if config.api_key else None
    CONFIG_PATH.write_text(
        json.dumps(serialized_config, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
