"""J.A.R.V.I.S. OMEGA - Master orchestrator (2000+ features, multi-tenant)."""

from __future__ import annotations

import threading
import time
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from .base import EventStore, logger
from .feature_registry import FeatureRegistry, MegaFeatureExecutor
from .tenant_manager import TenantManager
from .sentinel_system import SentinelSystem
from .netwatch_system import NetwatchSystem
from .powergrid_system import PowergridSystem
from .eyecore_system import EyecoreSystem
from .vox_system import VoxSystem
from .omega_ai_system import OmegaAISystem
from .homemind_system import HomemindSystem
from .bluelink_system import BluelinkSystem
from .extended_systems import (
    TerminalSystem,
    DashboardSystem,
    IntegrationsSystem,
    DevOpsSystem,
    WowSystem,
)


class OmegaOrchestrator:
    """Central hub wiring all OMEGA subsystems."""

    VERSION = "3.0.0-MEGA"

    def __init__(self):
        self.store = EventStore()
        self.tenants = TenantManager()
        self.registry = FeatureRegistry.get()
        self._listeners: List[Callable[[str, Dict], None]] = []
        self._scheduler_running = False
        self._current_tenant_id: Optional[str] = None

        def on_event(subsystem: str, event: Dict) -> None:
            for listener in self._listeners:
                try:
                    listener(subsystem, event)
                except Exception as e:
                    logger.error("Listener error: %s", e)

        kwargs = {"store": self.store, "on_event": on_event}

        self.sentinel = SentinelSystem(**kwargs)
        self.netwatch = NetwatchSystem(**kwargs)
        self.powergrid = PowergridSystem(**kwargs)
        self.eyecore = EyecoreSystem(**kwargs)
        self.vox = VoxSystem(**kwargs)
        self.omega_ai = OmegaAISystem(**kwargs)
        self.homemind = HomemindSystem(**kwargs)
        self.bluelink = BluelinkSystem(**kwargs)
        self.terminal = TerminalSystem(**kwargs)
        self.dashboard = DashboardSystem(**kwargs)
        self.integrations = IntegrationsSystem(**kwargs)
        self.devops = DevOpsSystem(**kwargs)
        self.wow = WowSystem(**kwargs)

        self._subsystems = {
            "SENTINEL": self.sentinel,
            "NETWATCH": self.netwatch,
            "POWERGRID": self.powergrid,
            "EYECORE": self.eyecore,
            "VOX": self.vox,
            "OMEGA_AI": self.omega_ai,
            "HOMEMIND": self.homemind,
            "BLUELINK": self.bluelink,
            "TERMINAL": self.terminal,
            "DASHBOARD": self.dashboard,
            "INTEGRATIONS": self.integrations,
            "DEVOPS": self.devops,
            "WOW": self.wow,
            "MEGA_EXECUTOR": None,
        }

        self.mega = MegaFeatureExecutor(
            store=self.store,
            on_event=on_event,
            subsystems=self._subsystems,
            tenant_manager=self.tenants,
        )
        self._subsystems["MEGA_EXECUTOR"] = self.mega

        default = self.tenants.get_tenant_by_slug("maison-principale")
        self._current_tenant_id = default["id"] if default else None

        logger.info("OMEGA Orchestrator v%s — %d features loaded", self.VERSION, self.FEATURE_COUNT)

    @property
    def FEATURE_COUNT(self) -> int:
        return self.registry.count

    def on_event(self, callback: Callable[[str, Dict], None]) -> None:
        self._listeners.append(callback)

    def set_tenant(self, tenant_id: str) -> Dict:
        ctx = self.tenants.get_tenant_context(tenant_id)
        self._current_tenant_id = tenant_id
        return ctx

    def get_current_tenant_id(self) -> Optional[str]:
        return self._current_tenant_id

    def get_full_status(self) -> Dict[str, Any]:
        tenant = self.tenants.get_tenant(self._current_tenant_id) if self._current_tenant_id else None
        subs = {}
        for name, sub in self._subsystems.items():
            if sub and hasattr(sub, "get_status"):
                subs[name] = sub.get_status()
        return {
            "version": self.VERSION,
            "features": self.FEATURE_COUNT,
            "categories": self.registry.categories(),
            "timestamp": datetime.now().isoformat(),
            "status": "ONLINE",
            "tenant": tenant,
            "subsystems": subs,
        }

    def get_feature_registry(self, category: Optional[str] = None, limit: int = 5000, offset: int = 0) -> List[Dict]:
        return self.registry.get_all(category, limit, offset)

    def search_features(self, query: str, limit: int = 50) -> List[Dict]:
        return self.registry.search(query, limit)

    def execute_feature(self, feature_id: int, params: Optional[Dict] = None, tenant_id: Optional[str] = None) -> Dict:
        tid = tenant_id or self._current_tenant_id
        return self.mega.execute(feature_id, tid, params)

    def run_scheduled_tasks(self) -> None:
        """Background scheduler: midnight lock, daily reports, speed tests."""
        self._scheduler_running = True
        last_midnight_check = -1

        while self._scheduler_running:
            now = datetime.now()
            if now.hour == 0 and now.minute < 2 and last_midnight_check != now.day:
                self.sentinel.schedule_midnight_lock()
                last_midnight_check = now.day
            if now.hour == 8 and now.minute == 0:
                self.omega_ai.morning_report()
                self.integrations.discord_daily_summary()
            if now.hour % 6 == 0 and now.minute == 0:
                self.netwatch.run_speed_test(scheduled=True)
            time.sleep(30)

    def start_scheduler(self) -> threading.Thread:
        t = threading.Thread(target=self.run_scheduled_tasks, daemon=True)
        t.start()
        return t

    def bootstrap_demo(self) -> Dict:
        """Initialize demo devices and run health check."""
        self.eyecore.register_camera("CAM-01", "Porte entrée", "Entrée")
        self.eyecore.register_face("FACE-001", "Propriétaire")
        self.bluelink.define_zone("home", 48.8566, 2.3522, 100)
        self.homemind.connect_mqtt()
        self.sentinel.arm()
        doctor = self.terminal.doctor()
        return {
            "bootstrap": "complete",
            "doctor": doctor,
            "features": self.FEATURE_COUNT,
            "tenant": self.tenants.get_tenant(self._current_tenant_id) if self._current_tenant_id else None,
        }


# Singleton
_orchestrator: Optional[OmegaOrchestrator] = None


def get_orchestrator() -> OmegaOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = OmegaOrchestrator()
    return _orchestrator
