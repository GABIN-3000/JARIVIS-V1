"""Base utilities for J.A.R.V.I.S. OMEGA subsystems."""

from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "jarvis_omega.db"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("JARVIS.OMEGA")


def new_id(prefix: str = "EVT") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def now_iso() -> str:
    return datetime.now().isoformat()


class EventStore:
    """Persistent event log for all subsystems."""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    subsystem TEXT NOT NULL,
                    feature TEXT NOT NULL,
                    payload TEXT,
                    severity TEXT DEFAULT 'INFO',
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS config_snapshots (
                    id TEXT PRIMARY KEY,
                    subsystem TEXT,
                    config TEXT,
                    created_at TEXT NOT NULL
                )
            """)
            conn.commit()

    def log(
        self,
        subsystem: str,
        feature: str,
        payload: Optional[Dict[str, Any]] = None,
        severity: str = "INFO",
    ) -> str:
        event_id = new_id("LOG")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO events (id, subsystem, feature, payload, severity, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (event_id, subsystem, feature, json.dumps(payload or {}), severity, now_iso()),
            )
            conn.commit()
        return event_id

    def get_timeline(self, subsystem: Optional[str] = None, limit: int = 100) -> List[Dict]:
        query = "SELECT * FROM events"
        params: tuple = ()
        if subsystem:
            query += " WHERE subsystem = ?"
            params = (subsystem,)
        query += " ORDER BY created_at DESC LIMIT ?"
        params = params + (limit,)
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


class SubsystemBase:
    """Base class for OMEGA feature subsystems."""

    NAME = "BASE"

    def __init__(self, store: EventStore, on_event: Optional[Callable[[str, Dict], None]] = None):
        self.store = store
        self.on_event = on_event
        self._state: Dict[str, Any] = {}

    def _emit(self, feature: str, payload: Optional[Dict] = None, severity: str = "INFO") -> Dict:
        event_id = self.store.log(self.NAME, feature, payload, severity)
        result = {"id": event_id, "subsystem": self.NAME, "feature": feature, "payload": payload or {}, "timestamp": now_iso()}
        if self.on_event:
            self.on_event(self.NAME, result)
        logger.info("[%s] %s -> %s", self.NAME, feature, payload)
        return result

    def get_status(self) -> Dict[str, Any]:
        return {"subsystem": self.NAME, "state": self._state, "active": True}
