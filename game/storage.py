import json
from pathlib import Path

from .config import DATA_DIR


def load_high_score() -> int:
    path = _score_path()
    if not path.exists():
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return int(data.get("high_score", 0))
    except Exception:
        return 0


def save_high_score(score: int) -> None:
    path = _score_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"high_score": int(score)}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _score_path() -> Path:
    return DATA_DIR / "high_score.json"
