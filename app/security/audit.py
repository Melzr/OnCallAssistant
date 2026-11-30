import json
import threading
import time
from pathlib import Path

from app import config

_lock = threading.Lock()


class AuditLog:
    """Append-only JSONL log of pipeline events."""

    def __init__(self, path: Path | None = None):
        self.path = path or config.VAR_DIR / "audit.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, incident_id: str, event: str, user: str, data: dict) -> None:
        rec = {"ts": time.time(), "incident_id": incident_id, "event": event, "user": user, "data": data}
        with _lock, self.path.open("a") as f:
            f.write(json.dumps(rec, default=str) + "\n")

    def read(self, incident_id: str) -> list[dict]:
        if not self.path.exists():
            return []
        with self.path.open() as f:
            return [r for r in map(json.loads, f) if r["incident_id"] == incident_id]
