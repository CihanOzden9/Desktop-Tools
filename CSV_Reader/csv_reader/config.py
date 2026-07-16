"""Kullanici ayarlarini (tema, son dosyalar) JSON olarak saklar."""
from __future__ import annotations

import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".csv_reader_config.json"
MAX_RECENT = 8

DEFAULTS = {
    "theme": "light",
    "recent_files": [],
    "last_dir": str(Path.home()),
}


def load_config() -> dict:
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return {**DEFAULTS, **data}
    except (OSError, json.JSONDecodeError):
        return dict(DEFAULTS)


def save_config(config: dict) -> None:
    try:
        CONFIG_PATH.write_text(
            json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass  # Ayar kaydedilemezse uygulama calismaya devam etsin


def add_recent_file(config: dict, path: str) -> None:
    recent = config.get("recent_files", [])
    if path in recent:
        recent.remove(path)
    recent.insert(0, path)
    config["recent_files"] = recent[:MAX_RECENT]
