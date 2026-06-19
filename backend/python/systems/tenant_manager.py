"""Multi-tenant (foyers / organisations) pour J.A.R.V.I.S. OMEGA."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .base import DATA_DIR, now_iso

TENANT_DB = DATA_DIR / "jarvis_tenants.db"


class TenantManager:
    """Gère plusieurs foyers (tenants) sur une même instance JARVIS."""

    def __init__(self, db_path: Path = TENANT_DB):
        self.db_path = db_path
        self._init_db()
        self._ensure_default_tenant()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS tenants (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    slug TEXT UNIQUE NOT NULL,
                    timezone TEXT DEFAULT 'Europe/Paris',
                    plan TEXT DEFAULT 'omega',
                    config TEXT DEFAULT '{}',
                    active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tenant_users (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    email TEXT NOT NULL,
                    role TEXT DEFAULT 'member',
                    display_name TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (tenant_id) REFERENCES tenants(id)
                );
                CREATE TABLE IF NOT EXISTS tenant_features (
                    tenant_id TEXT NOT NULL,
                    feature_id INTEGER NOT NULL,
                    enabled INTEGER DEFAULT 1,
                    config TEXT DEFAULT '{}',
                    PRIMARY KEY (tenant_id, feature_id)
                );
            """)

    def _ensure_default_tenant(self) -> None:
        if not self.get_tenant_by_slug("maison-principale"):
            self.create_tenant("Maison Principale", "maison-principale", admin_email="admin@jarvis.home")

    def create_tenant(
        self,
        name: str,
        slug: str,
        timezone: str = "Europe/Paris",
        plan: str = "omega",
        admin_email: str = "",
        config: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        tenant_id = f"TNT-{uuid.uuid4().hex[:10].upper()}"
        user_id = f"USR-{uuid.uuid4().hex[:10].upper()}"
        ts = now_iso()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO tenants (id, name, slug, timezone, plan, config, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (tenant_id, name, slug, timezone, plan, json.dumps(config or {}), ts),
            )
            if admin_email:
                conn.execute(
                    "INSERT INTO tenant_users (id, tenant_id, email, role, display_name, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (user_id, tenant_id, admin_email, "admin", name, ts),
                )
            conn.commit()
        return self.get_tenant(tenant_id)

    def get_tenant(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM tenants WHERE id = ?", (tenant_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["config"] = json.loads(d.get("config") or "{}")
        return d

    def get_tenant_by_slug(self, slug: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM tenants WHERE slug = ?", (slug,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["config"] = json.loads(d.get("config") or "{}")
        return d

    def list_tenants(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM tenants WHERE active = 1 ORDER BY created_at").fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["config"] = json.loads(d.get("config") or "{}")
            result.append(d)
        return result

    def set_feature_enabled(self, tenant_id: str, feature_id: int, enabled: bool) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO tenant_features (tenant_id, feature_id, enabled, config) VALUES (?, ?, ?, '{}')",
                (tenant_id, feature_id, 1 if enabled else 0),
            )
            conn.commit()

    def is_feature_enabled(self, tenant_id: str, feature_id: int) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT enabled FROM tenant_features WHERE tenant_id = ? AND feature_id = ?",
                (tenant_id, feature_id),
            ).fetchone()
        return True if row is None else bool(row[0])

    def get_tenant_context(self, tenant_id: str) -> Dict[str, Any]:
        tenant = self.get_tenant(tenant_id)
        if not tenant:
            raise ValueError(f"Tenant inconnu: {tenant_id}")
        with sqlite3.connect(self.db_path) as conn:
            users = conn.execute(
                "SELECT email, role, display_name FROM tenant_users WHERE tenant_id = ?", (tenant_id,)
            ).fetchall()
        return {
            **tenant,
            "users": [{"email": u[0], "role": u[1], "name": u[2]} for u in users],
        }
