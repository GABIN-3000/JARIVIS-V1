"""Configuration et thèmes du terminal JARVIS."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "terminal"
DATA_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_PATH = DATA_DIR / "terminal_config.json"
SESSION_DIR = DATA_DIR / "sessions"


THEMES = {
    "iron_man": {"prompt": "\033[96m", "accent": "\033[36m", "success": "\033[92m", "warn": "\033[93m", "error": "\033[91m", "reset": "\033[0m", "bg": "\033[40m"},
    "matrix": {"prompt": "\033[32m", "accent": "\033[92m", "success": "\033[32m", "warn": "\033[33m", "error": "\033[31m", "reset": "\033[0m", "bg": "\033[40m"},
    "crt": {"prompt": "\033[92m", "accent": "\033[32m", "success": "\033[92m", "warn": "\033[93m", "error": "\033[91m", "reset": "\033[0m", "bg": "\033[40m"},
    "minimal": {"prompt": "", "accent": "", "success": "", "warn": "", "error": "", "reset": "", "bg": ""},
}

ASCII_LOGO = r"""
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
         OMEGA TERMINAL v3.0 — Just A Rather Very Intelligent System
"""


@dataclass
class TerminalState:
    theme: str = "iron_man"
    prompt_style: str = "JARVIS>"
    font: str = "Consolas"
    compact: bool = False
    verbose: bool = True
    sound_enabled: bool = False
    colorblind_mode: bool = False
    admin_mode: bool = False
    read_only_guest: bool = False
    admin_since: Optional[str] = None
    admin_2fa_token: Optional[str] = None
    persona: str = "stark"
    aliases: Dict[str, str] = field(default_factory=dict)
    feature_flags: Dict[str, bool] = field(default_factory=dict)
    session_log: List[Dict[str, Any]] = field(default_factory=list)
    history: List[str] = field(default_factory=list)
    history_index: int = -1
    last_domotic_action: Optional[Dict] = None
    days_without_incident: int = 42
    achievements: List[str] = field(default_factory=list)
    maintenance_mode: bool = False
    admin_whitelist_ips: List[str] = field(default_factory=lambda: ["127.0.0.1", "::1"])
    babysitter_pin: Optional[str] = None
    admin_sessions: List[Dict] = field(default_factory=list)
    ai_conversation: List[Dict] = field(default_factory=list)
    learning_mode: bool = True

    def save(self) -> None:
        data = {k: v for k, v in asdict(self).items() if k not in ("session_log", "history", "ai_conversation")}
        CONFIG_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls) -> "TerminalState":
        if CONFIG_PATH.exists():
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            state = cls()
            for k, v in data.items():
                if hasattr(state, k):
                    setattr(state, k, v)
            return state
        return cls()

    def theme_colors(self) -> Dict[str, str]:
        t = THEMES.get(self.theme, THEMES["iron_man"])
        if self.colorblind_mode:
            return {**t, "success": t["accent"], "warn": t["prompt"], "error": t["accent"]}
        hour = datetime.now().hour
        if self.theme == "iron_man" and (hour >= 20 or hour < 7):
            return {**t, "prompt": "\033[94m"}  # adaptatif nuit
        return t

    def get_prompt(self, tenant_slug: str = "maison") -> str:
        styles = {
            "JARVIS>": f"[{tenant_slug}] JARVIS> ",
            "OMEGA>": f"[{tenant_slug}] OMEGA> ",
            "stark@tower>": f"stark@tower:{tenant_slug}$ ",
        }
        base = styles.get(self.prompt_style, self.prompt_style)
        if self.maintenance_mode:
            base = "[MAINT] " + base
        c = self.theme_colors()
        return f"{c['prompt']}{base}{c['reset']}"

    def log_session(self, command: str, result: str) -> None:
        self.session_log.append({"time": datetime.now().isoformat(), "command": command, "result": result[:500]})

    def export_session(self, fmt: str = "json") -> Path:
        SESSION_DIR.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        if fmt == "txt":
            path = SESSION_DIR / f"session_{ts}.txt"
            lines = [f"{e['time']}  {e['command']}\n  -> {e['result']}\n" for e in self.session_log]
            path.write_text("\n".join(lines), encoding="utf-8")
        else:
            path = SESSION_DIR / f"session_{ts}.json"
            path.write_text(json.dumps(self.session_log, indent=2, ensure_ascii=False), encoding="utf-8")
        return path

    def check_admin_timeout(self) -> bool:
        if not self.admin_mode or not self.admin_since:
            return self.admin_mode
        since = datetime.fromisoformat(self.admin_since)
        if datetime.now() - since > timedelta(minutes=15):
            self.admin_mode = False
            self.admin_since = None
            return False
        return True

    def require_admin(self, command: str, critical: bool = False) -> Optional[str]:
        if self.read_only_guest:
            return "Mode lecture seule — commande refusée."
        if not self.check_admin_timeout():
            if critical:
                return "Session admin expirée (15 min). Utilisez: admin <code>"
        if critical and not self.admin_mode:
            return "Admin requis. Commande: admin 0000"
        if critical and self.admin_2fa_token != "verified":
            return "2FA requis avant action critique. Commande: admin 2fa <token>"
        return None

    def resolve_alias(self, line: str) -> str:
        parts = line.strip().split(maxsplit=1)
        if parts and parts[0] in self.aliases:
            rest = parts[1] if len(parts) > 1 else ""
            return f"{self.aliases[parts[0]]} {rest}".strip()
        if line.startswith("alias "):
            return line
        # alias lights="jarvis scene cinema" format
        for name, target in self.aliases.items():
            if line == name or line.startswith(name + " "):
                return line.replace(name, target, 1)
        return line

JARVIS_QUOTES = [
    "Tous les systèmes sont opérationnels, monsieur.",
    "Parfois, il faut courir avant de savoir marcher.",
    "Je suis JARVIS — votre assistant domotique.",
    "Shall I render using proposed specifications?",
    "Sir, the weather is partially cloudy — 14 degrees.",
]
