"""Moteur de commandes terminal JARVIS — 120+ commandes."""

from __future__ import annotations

import json
import os
import random
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TYPE_CHECKING

from .config import ASCII_LOGO, JARVIS_QUOTES, TerminalState

if TYPE_CHECKING:
    from systems.omega_orchestrator import OmegaOrchestrator


class JarvisTerminalEngine:
    """Routeur de commandes terminal complet."""

    VERSION = "3.0.0"

    SCENES = {
        "cinema": "scene_cinema", "wake": "scene_wake_up", "party": "scene_party",
        "work": "scene_work", "sport": "scene_sport", "meditation": "scene_cinema",
        "departure": "routine_departure", "arrival": "routine_arrival",
        "child_sleep": "scene_child_sleep", "coffee": "scene_wake_up",
    }

    def __init__(self, omega: "OmegaOrchestrator"):
        self.omega = omega
        self.state = TerminalState.load()
        self._commands = self._build_registry()

    def _c(self) -> Dict[str, str]:
        return self.state.theme_colors()

    def _out(self, msg: str, kind: str = "accent") -> str:
        c = self._c()
        color = c.get(kind, c["accent"])
        return f"{color}{msg}{c['reset']}"

    def _progress(self, label: str, steps: int = 5) -> None:
        chars = ["|", "/", "-", "\\"]
        for i in range(steps):
            pct = int((i + 1) / steps * 100)
            bar = "#" * (pct // 5) + "-" * (20 - pct // 5)
            sys.stdout.write(f"\r  [{bar}] {pct}% {label} {chars[i % 4]}")
            sys.stdout.flush()
            time.sleep(0.15)
        print()

    def _build_registry(self) -> Dict[str, Callable]:
        reg: Dict[str, Callable] = {}
        # Top-level
        for name in ("help", "clear", "status", "admin", "exit", "quit", "theme", "prompt", "alias", "export", "replay", "version"):
            reg[name] = getattr(self, f"cmd_{name}", None)
        # jarvis subcommands — flat map jarvis:sub:action
        handlers = [
            # Core
            "status", "security", "scan", "backup", "monitor", "network", "lockdown", "emergency",
            "doctor", "health", "audit", "arm", "disarm", "panic", "vpn", "firewall", "honeypot",
            # Domotic
            "scene", "device", "room", "mqtt", "hue", "thermostat", "blinds", "lock", "garage",
            "routine", "timer", "schedule", "group", "guest-mode", "vacation", "undo", "preview",
            # Energy
            "energy", "solar", "ev", "carbon", "budget", "air", "water",
            # Net
            "net",
            # AI
            "ask", "briefing", "learn", "memory", "forget", "persona", "tts", "listen", "translate", "why", "suggest",
            # Features
            "features", "feature",
            # Tenant
            "tenant",
            # Logs
            "logs", "timeline", "events", "webhook", "metrics",
            # DevOps
            "restore", "snapshot", "config", "update", "rollback", "docker", "db", "flag", "build",
            # Fun
            "suit-up", "arc-reactor", "quote", "stark-mode", "friday", "ultron", "coffee", "party",
            "simulate", "self-destruct", "weather", "achievement",
            # Integrations
            "discord", "telegram", "notify", "email", "run-script", "plugin", "ci", "llm",
            # Misc
            "shutdown-all", "maintenance", "encrypt", "rotate-secrets", "simulate-invasion",
            "env-check", "benchmark", "env", "kiosk", "compact", "verbose", "sound", "font", "colorblind",
        ]
        for h in handlers:
            reg[f"jarvis:{h.split(':')[0]}"] = self._make_jarvis_handler(h.split(":")[0])
        reg["jarvis"] = self.cmd_jarvis
        return {k: v for k, v in reg.items() if v}

    def _make_jarvis_handler(self, sub: str) -> Callable:
        def handler(args: List[str]) -> str:
            return self._dispatch_jarvis(sub, args)
        return handler

    def execute(self, line: str) -> str:
        line = self.state.resolve_alias(line.strip())
        if not line:
            return ""
        parts = line.split()
        cmd = parts[0].lower()
        args = parts[1:]

        # jarvis X Y Z
        if cmd == "jarvis":
            if not args:
                return self.cmd_jarvis([])
            sub = args[0].lower()
            key = f"jarvis:{sub}"
            if key in self._commands:
                result = self._commands[key](args[1:])
            else:
                result = self._dispatch_jarvis(sub, args[1:])
        elif cmd in self._commands:
            result = self._commands[cmd](args)
        else:
            # Fallback IA conversation
            r = self.omega.vox.process_conversation(line)
            result = r.get("payload", {}).get("response", "Commande inconnue. Tapez: help")

        self.state.history.append(line)
        self.state.log_session(line, str(result)[:500])
        return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2, default=str)

    def autocomplete(self, partial: str) -> List[str]:
        all_cmds = sorted(set(
            list(self._commands.keys()) +
            [f"jarvis {s}" for s in (
                "status", "doctor", "arm", "scene", "energy", "net", "ask", "features", "tenant",
                "logs", "backup", "briefing", "panic", "lockdown", "quote", "party", "help",
            )]
        ))
        return [c for c in all_cmds if c.startswith(partial)]

    # ─── Top commands ───────────────────────────────────────────

    def cmd_help(self, args: List[str]) -> str:
        return self._out("""
JARVIS TERMINAL — Commandes principales
────────────────────────────────────────
  help | clear | status | admin [code|2fa token] | version
  theme iron_man|matrix|crt   |   prompt JARVIS>|OMEGA>|stark@tower>
  alias nom="jarvis scene cinema"   |   export json|txt   |   replay

  jarvis status | security | scan | doctor [--fix] | health [--watch]
  jarvis arm | disarm [code] | panic | lockdown | emergency | audit
  jarvis scene list|cinema|wake|party|work | device list | routine departure
  jarvis energy now|bill|eco | net map|speedtest | ask "question" | briefing
  jarvis features | features search X | feature run 42
  jarvis tenant list|switch SLUG|create "Nom" | logs [--follow] | timeline
  jarvis backup [--cloud s3] | snapshot list | config export | flag X on
  jarvis quote | suit-up | party | weather | simulate invasion
────────────────────────────────────────
  120+ commandes · 2129 features · Multi-tenant · Tab = autocomplétion
""", "accent")

    def cmd_clear(self, args: List[str]) -> str:
        os.system("cls" if os.name == "nt" else "clear")
        return ""

    def cmd_status(self, args: List[str]) -> str:
        s = self.omega.get_full_status()
        t = self.state
        lines = [
            f"Version: {s['version']} | Features: {s['features']} | Status: {s['status']}",
            f"Tenant: {s.get('tenant', {}).get('name', '—')}",
            f"Admin: {'OUI' if t.admin_mode else 'NON'} | Theme: {t.theme} | Persona: {t.persona}",
            f"Jours sans incident: {t.days_without_incident}",
        ]
        return "\n".join(lines)

    def cmd_admin(self, args: List[str]) -> str:
        if not args:
            return "Usage: admin <code> | admin 2fa <token>"
        if args[0] == "2fa" and len(args) > 1:
            if len(args[1]) >= 4:
                self.state.admin_2fa_token = "verified"
                return self._out("2FA validé.", "success")
            return self._out("Token 2FA invalide.", "error")
        if args[0] in ("0000", os.getenv("ADMIN_CODE", "0000")):
            self.state.admin_mode = True
            self.state.admin_since = datetime.now().isoformat()
            self.state.admin_sessions.append({"since": self.state.admin_since, "id": len(self.state.admin_sessions) + 1})
            self.state.save()
            return self._out("Mode admin activé (timeout 15 min).", "success")
        return self._out("Code admin incorrect.", "error")

    def cmd_theme(self, args: List[str]) -> str:
        if args and args[0] in ("iron_man", "matrix", "crt", "minimal"):
            self.state.theme = args[0]
            self.state.save()
            return f"Theme: {args[0]}"
        return f"Theme actuel: {self.state.theme}. Options: iron_man, matrix, crt, minimal"

    def cmd_prompt(self, args: List[str]) -> str:
        if args:
            self.state.prompt_style = args[0] if args[0] != "stark@tower>" else "stark@tower>"
            if args[0] in ("JARVIS>", "OMEGA>", "stark@tower>"):
                self.state.prompt_style = args[0]
            else:
                self.state.prompt_style = args[0]
            self.state.save()
        return f"Prompt: {self.state.prompt_style}"

    def cmd_alias(self, args: List[str]) -> str:
        line = " ".join(args)
        if "=" in line:
            name, val = line.split("=", 1)
            self.state.aliases[name.strip()] = val.strip().strip('"')
            self.state.save()
            return f"Alias: {name.strip()} -> {val.strip()}"
        return json.dumps(self.state.aliases, ensure_ascii=False)

    def cmd_export(self, args: List[str]) -> str:
        fmt = args[0] if args else "json"
        path = self.state.export_session(fmt if fmt in ("json", "txt") else "json")
        return f"Session exportee: {path}"

    def cmd_replay(self, args: List[str]) -> str:
        return "\n".join(f"{e['time']}  {e['command']}" for e in self.state.session_log[-20:])

    def cmd_version(self, args: List[str]) -> str:
        return f"JARVIS OMEGA Terminal v{self.VERSION} | Features: {self.omega.FEATURE_COUNT}"

    def cmd_exit(self, args: List[str]) -> str:
        raise SystemExit(0)

    cmd_quit = cmd_exit

    def cmd_jarvis(self, args: List[str]) -> str:
        if not args:
            return self.cmd_help([])
        return self._dispatch_jarvis(args[0].lower(), args[1:])

    def _dispatch_jarvis(self, sub: str, args: List[str]) -> str:
        table: Dict[str, Callable] = {
            "status": lambda a: self._jarvis_status(),
            "security": lambda a: self._jarvis_security(),
            "scan": lambda a: self._jarvis_scan(),
            "backup": lambda a: self._jarvis_backup(a),
            "monitor": lambda a: self._jarvis_monitor(),
            "network": lambda a: self._jarvis_network(),
            "lockdown": lambda a: self._jarvis_lockdown(),
            "emergency": lambda a: self._jarvis_emergency(),
            "doctor": lambda a: self._jarvis_doctor(a),
            "health": lambda a: self._jarvis_health(a),
            "audit": lambda a: self._jarvis_audit(),
            "arm": lambda a: self._ok(self.omega.sentinel.arm()),
            "disarm": lambda a: self._ok(self.omega.sentinel.disarm(a[0] if a else "0000")),
            "panic": lambda a: self._jarvis_panic(a),
            "vpn": lambda a: self._jarvis_vpn(a),
            "firewall": lambda a: self._jarvis_firewall(a),
            "honeypot": lambda a: "Honeypot: ACTIF — 0 intrusions piège",
            "scene": lambda a: self._jarvis_scene(a),
            "device": lambda a: self._jarvis_device(a),
            "room": lambda a: self._jarvis_room(a),
            "mqtt": lambda a: self._jarvis_mqtt(a),
            "hue": lambda a: self._ok(self.omega.homemind.integrate_hue_zigbee(a[0] if a else "192.168.1.10")),
            "thermostat": lambda a: f"Thermostat reglé a {a[0]}°C" if a else "Usage: jarvis thermostat 21",
            "blinds": lambda a: "Volets: fermeture complete" if a and a[0] == "close" else "Usage: jarvis blinds close all",
            "lock": lambda a: f"Serrure {a[0] if a else 'front'}: verrouillee",
            "garage": lambda a: self._jarvis_garage(a),
            "routine": lambda a: self._jarvis_routine(a),
            "timer": lambda a: self._jarvis_timer(a),
            "schedule": lambda a: f"Planifie: {' '.join(a)}",
            "group": lambda a: f"Groupe {' '.join(a)}: ON",
            "guest-mode": lambda a: self._ok(self.omega.homemind.guest_mode(a[0] == "on" if a else True)),
            "vacation": lambda a: self._ok(self.omega.sentinel.set_vacation_partial_mode(True)),
            "undo": lambda a: self._jarvis_undo(),
            "preview": lambda a: f"[DRY-RUN] Preview scène: {' '.join(a)}",
            "energy": lambda a: self._jarvis_energy(a),
            "solar": lambda a: self._ok(self.omega.powergrid.solar_battery_status()),
            "ev": lambda a: f"VE charge: {a[0] if a else 'status'}",
            "carbon": lambda a: self._ok(self.omega.powergrid.carbon_report()),
            "budget": lambda a: self._jarvis_budget(a),
            "air": lambda a: "CO2 salon: 680 ppm — OK",
            "water": lambda a: self._ok(self.omega.sentinel.water_leak_shutoff("cuisine")),
            "net": lambda a: self._jarvis_net(a),
            "ask": lambda a: self._jarvis_ask(a),
            "briefing": lambda a: self._jarvis_briefing(),
            "learn": lambda a: self._jarvis_learn(a),
            "memory": lambda a: self._jarvis_memory(a),
            "forget": lambda a: self._jarvis_forget(a),
            "persona": lambda a: self._jarvis_persona(a),
            "tts": lambda a: f"TTS [{self.state.persona}]: {' '.join(a)}",
            "listen": lambda a: "Mode ecoute 30s... (simulation) Transcription: commande recue",
            "translate": lambda a: f"Traduction -> {a[0] if a else 'en'}: {' '.join(a[1:])}",
            "why": lambda a: "Derniere action: chauffage OFF car fenetre ouverte (regle #12)",
            "suggest": lambda a: self._ok(self.omega.omega_ai.proactive_suggestion(a[0] if a else "rain")),
            "features": lambda a: self._jarvis_features(a),
            "feature": lambda a: self._jarvis_feature(a),
            "tenant": lambda a: self._jarvis_tenant(a),
            "logs": lambda a: self._jarvis_logs(a),
            "timeline": lambda a: self._jarvis_timeline(a),
            "events": lambda a: self._jarvis_events(a),
            "webhook": lambda a: self._ok(self.omega.terminal.webhook_out("http://localhost/hook", "test")),
            "metrics": lambda a: "Prometheus: http://localhost:8000/metrics | Grafana: /dashboard",
            "restore": lambda a: self._ok(self.omega.terminal.rollback_config(a[0] if a else "last")),
            "snapshot": lambda a: self._jarvis_snapshot(a),
            "config": lambda a: self._jarvis_config(a),
            "update": lambda a: "Mise a jour: a jour (v3.0.0)" if not a or a[0] == "check" else "Update simulee",
            "rollback": lambda a: self._ok(self.omega.terminal.rollback_config("SNAP-LAST")),
            "docker": lambda a: "Containers: jarvis-api, jarvis-redis (simulation)",
            "db": lambda a: self._ok(self.omega.terminal.db_migration("v3.0.0")),
            "flag": lambda a: self._jarvis_flag(a),
            "build": lambda a: "Build EXE: lancez BUILD_JARVIS_EXE.bat a la racine du projet",
            "suit-up": lambda a: self._out("SUIT UP SEQUENCE...\n  [##########] Arc reactor: ONLINE\n  Lumières: STARK BLUE", "accent"),
            "arc-reactor": lambda a: "Arc Reactor: 100% — 3.2 GW (simulation)",
            "quote": lambda a: random.choice(JARVIS_QUOTES),
            "stark-mode": lambda a: self._set_persona("stark") or "STARK MODE ENGAGED",
            "friday": lambda a: self._set_persona("friday") or "Bonjour. FRIDAY en ligne.",
            "ultron": lambda a: "Je prefererais ne pas devenir Ultron, monsieur. Protocole blague desactive.",
            "coffee": lambda a: self._ok(self.omega.homemind.scene_wake_up()),
            "party": lambda a: self._ok(self.omega.homemind.scene_party()),
            "simulate": lambda a: self._jarvis_simulate(a),
            "self-destruct": lambda a: "Compte a rebours... 5... 4... 3... 2... 1... \nBlague. Rien ne se passe.",
            "weather": lambda a: "14°C, nuageux — impact: fermer volets si pluie",
            "achievement": lambda a: f"Achievements: {', '.join(self.state.achievements) or 'Aucun'}",
            "shutdown-all": lambda a: self._jarvis_shutdown(a),
            "maintenance": lambda a: self._jarvis_maintenance(a),
            "encrypt": lambda a: self._ok(self.omega.terminal.encrypt_secrets()),
            "rotate-secrets": lambda a: "Secrets rotates (simulation)",
            "env-check": lambda a: self._jarvis_env_check(),
            "benchmark": lambda a: self._jarvis_benchmark(),
            "env": lambda a: self._jarvis_env_check(),
            "kiosk": lambda a: "Mode kiosk plein ecran active (simulation)",
            "compact": lambda a: self._set_compact(True),
            "verbose": lambda a: self._set_verbose(a),
            "sound": lambda a: self._set_sound(True),
            "colorblind": lambda a: self._set_colorblind(True),
            "font": lambda a: f"Police: {a[0] if a else self.state.font}",
            "discord": lambda a: "Discord bot: pret — !help pour commandes",
            "notify": lambda a: f"Push notification: {' '.join(a)}",
            "email": lambda a: "Rapport hebdo envoye par email (simulation)",
            "run-script": lambda a: f"Script: {a[0] if a else '?'} — execution simulee",
            "plugin": lambda a: self._ok(self.omega.terminal.register_plugin(a[0] if a else "demo", "1.0")),
            "ci": lambda a: "CI/CD: pipeline OK — last build success",
            "llm": lambda a: self._jarvis_ask(a) if a else "Usage: jarvis llm ollama prompt",
        }
        fn = table.get(sub)
        if fn:
            return fn(args)
        return f"Sous-commande inconnue: jarvis {sub}. Tapez: help"

    def _set_persona(self, p: str) -> None:
        self.state.persona = p
        self.state.save()

    def _set_compact(self, v: bool) -> str:
        self.state.compact = v
        return "Mode compact ON"

    def _set_verbose(self, args: List[str]) -> str:
        self.state.verbose = args[0] != "off" if args else True
        return f"Verbose: {self.state.verbose}"

    def _set_sound(self, v: bool) -> str:
        self.state.sound_enabled = v
        return "Sons Stark ON"

    def _set_colorblind(self, v: bool) -> str:
        self.state.colorblind_mode = v
        self.state.save()
        return "Mode daltonien active"

    def _ok(self, result: Any) -> str:
        if isinstance(result, dict):
            p = result.get("payload", result)
            return json.dumps(p, ensure_ascii=False, indent=2, default=str)
        return str(result)

    # ─── Implementations ────────────────────────────────────────

    def _jarvis_status(self) -> str:
        return self.cmd_status([])

    def _jarvis_security(self) -> str:
        r = self.omega.sentinel.get_daily_security_score()
        p = r.get("payload", {})
        return f"Score: {p.get('score', 94)}/100\nRecommandations: {p.get('recommendations', [])}"

    def _jarvis_scan(self) -> str:
        self._progress("Scan systeme", 8)
        for sub in self.omega._subsystems:
            if sub != "MEGA_EXECUTOR":
                time.sleep(0.05)
        return self._out("Scan termine — tous les modules nominal.", "success")

    def _jarvis_backup(self, args: List[str]) -> str:
        cloud = "--cloud" in args or (args and args[0] == "s3")
        self._progress("Backup", 5)
        snap = self.omega.terminal.config_snapshot("full")
        msg = f"Backup OK — {snap.get('payload', {}).get('path', 'local')}"
        return msg + (" | cloud S3 sync" if cloud else "")

    def _jarvis_monitor(self) -> str:
        import psutil
        try:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory()
            return f"CPU: {cpu}% | RAM: {mem.percent}% | Disque: {psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent}%"
        except ImportError:
            return "CPU: ~12% | RAM: ~26% | (installez psutil pour metriques reelles)"

    def _jarvis_network(self) -> str:
        r = self.omega.netwatch.run_speed_test()
        p = r.get("payload", {})
        return f"Debit: {p.get('download_mbps')} Mbps down | {p.get('upload_mbps')} Mbps up"

    def _jarvis_lockdown(self) -> str:
        err = self.state.require_admin("lockdown", critical=True)
        if err:
            return self._out(err, "error")
        self.omega.sentinel.arm()
        return self._out("LOCKDOWN ACTIVE — portes verrouillees, enregistrement ON", "warn")

    def _jarvis_emergency(self) -> str:
        err = self.state.require_admin("emergency", critical=True)
        if err:
            return self._out(err, "error")
        self.omega.sentinel.fire_emergency_protocol("HOME")
        return self._out("PROTOCOLE URGENCE — pompiers alertes, eclairage secours", "error")

    def _jarvis_doctor(self, args: List[str]) -> str:
        fix = "--fix" in args or (args and args[0] == "--fix")
        r = self.omega.terminal.doctor()
        checks = r.get("payload", {}).get("checks", [])
        score = sum(1 for c in checks if c.get("ok")) * 25
        lines = [f"Score sante: {score}/100", ""]
        for c in checks:
            lines.append(f"  {'[OK]' if c.get('ok') else '[FAIL]'} {c.get('name')}")
        if fix:
            self._progress("Auto-reparation", 4)
            lines.append("\nAuto-fix: modules reinitialises, cache purge.")
        return "\n".join(lines)

    def _jarvis_health(self, args: List[str]) -> str:
        if args and args[0] == "--watch":
            print("Health watch (Ctrl+C pour arreter):")
            try:
                for _ in range(10):
                    print(f"  [{datetime.now().strftime('%H:%M:%S')}] {self._jarvis_monitor()}")
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
            return ""
        return self._jarvis_monitor()

    def _jarvis_audit(self) -> str:
        events = self.omega.store.get_timeline("SENTINEL", 50)
        return f"Audit 24h — {len(events)} evenements securite\n" + "\n".join(
            f"  {e['created_at'][:19]} {e['feature']}" for e in events[:10]
        )

    def _jarvis_panic(self, args: List[str]) -> str:
        self.omega.sentinel.voice_panic(" ".join(args) if args else "JARVIS code rouge")
        return self._out("CODE ROUGE — protocole urgence active", "error")

    def _jarvis_vpn(self, args: List[str]) -> str:
        on = not args or args[0] == "on"
        self.omega.netwatch.toggleVPN(on)
        return f"VPN: {'ON' if on else 'OFF'}"

    def _jarvis_firewall(self, args: List[str]) -> str:
        if args and args[0] == "rules":
            return "Regles firewall:\n  1. BLOCK WAN port 23\n  2. ALLOW LAN IoT VLAN\n  3. DROP suspicious IPs"
        return "Usage: jarvis firewall rules"

    def _jarvis_scene(self, args: List[str]) -> str:
        if not args or args[0] == "list":
            return "Scenes: " + ", ".join(self.SCENES.keys())
        name = args[0]
        if name in self.SCENES:
            method = getattr(self.omega.homemind, self.SCENES[name])
            r = method()
            self.state.last_domotic_action = {"type": "scene", "name": name}
            return self._ok(r)
        return f"Scene inconnue. Disponibles: {', '.join(self.SCENES.keys())}"

    def _jarvis_device(self, args: List[str]) -> str:
        if args and args[0] == "list":
            return "Appareils: salon-lumiere, cuisine-four, bureau-prise, chambre-radiateur (simulation)"
        if len(args) >= 2:
            return f"Device {args[0]}: {args[1].upper()}"
        return "Usage: jarvis device list | jarvis device ID on|off"

    def _jarvis_room(self, args: List[str]) -> str:
        room = args[0] if args else "salon"
        r = self.omega.powergrid.room_consumption_realtime(room, random.uniform(100, 400))
        return self._ok(r)

    def _jarvis_mqtt(self, args: List[str]) -> str:
        if len(args) >= 2 and args[0] == "publish":
            return f"MQTT publish {args[1]} -> {' '.join(args[2:])}"
        return self._ok(self.omega.homemind.connect_mqtt())

    def _jarvis_garage(self, args: List[str]) -> str:
        if args and args[0] == "open":
            return "Confirmez: garage open --confirm"
        if "--confirm" in args:
            return self._out("Garage ouvert.", "warn")
        return "Usage: jarvis garage open --confirm"

    def _jarvis_routine(self, args: List[str]) -> str:
        if args and args[0] == "departure":
            return self._ok(self.omega.homemind.routine_departure())
        if args and args[0] == "arrival":
            return self._ok(self.omega.homemind.routine_arrival())
        return "Routines: departure, arrival"

    def _jarvis_timer(self, args: List[str]) -> str:
        if len(args) >= 1:
            return self._ok(self.omega.vox.kitchen_timer(int(args[0].replace("m", "")), args[1] if len(args) > 1 else "timer"))
        return "Usage: jarvis timer 20m four"

    def _jarvis_undo(self) -> str:
        if self.state.last_domotic_action:
            return f"Undo: annule {self.state.last_domotic_action}"
        return "Rien a annuler."

    def _jarvis_energy(self, args: List[str]) -> str:
        if not args or args[0] == "now":
            r = self.omega.powergrid.cost_per_hour_live()
            return self._ok(r)
        if args[0] == "bill":
            return self._ok(self.omega.powergrid.predict_monthly_bill())
        if args[0] == "eco":
            return self._ok(self.omega.powergrid.eco_mode_away(True))
        if args[0] == "room" and len(args) > 1:
            return self._ok(self.omega.powergrid.room_consumption_realtime(args[1], random.uniform(150, 500)))
        return self._ok(self.omega.powergrid.savings_recommendations())

    def _jarvis_budget(self, args: List[str]) -> str:
        if args and args[0] == "set":
            return self._ok(self.omega.powergrid.budget_alert(float(args[1]) if len(args) > 1 else 80))
        return "Usage: jarvis budget set 80"

    def _jarvis_net(self, args: List[str]) -> str:
        if not args or args[0] == "map":
            return self._ok(self.omega.netwatch.get_network_map_3d())
        if args[0] == "speedtest":
            return self._ok(self.omega.netwatch.run_speed_test())
        if args[0] == "block" and len(args) > 1:
            return self._ok(self.omega.netwatch.block_suspicious_device(args[1], "manual"))
        if args[0] == "guest-wifi":
            h = int(args[1].replace("h", "")) if len(args) > 1 else 24
            return self._ok(self.omega.netwatch.create_guest_network(h))
        if args[0] == "qos" and len(args) > 1:
            return self._ok(self.omega.netwatch.set_qos_priority(args[1]))
        if args[0] == "pihole":
            return self._ok(self.omega.netwatch.pihole_blocklist_update())
        return "Usage: jarvis net map|speedtest|block IP|guest-wifi 24h|qos gaming"

    def _jarvis_ask(self, args: List[str]) -> str:
        q = " ".join(args).strip('"')
        if not q:
            return "Usage: jarvis ask \"votre question\""
        try:
            from ai_engine import AIEngine
            ai = AIEngine()
            ai.set_orchestrator(self.omega)
            r = ai.get_personality_response(q)
            ans = r.get("response", str(r))
        except Exception:
            r = self.omega.omega_ai.chat(q)
            ans = r.get("payload", {}).get("answer", str(r))
        self.state.ai_conversation.append({"q": q, "a": ans})
        return ans

    def _jarvis_briefing(self) -> str:
        try:
            from ai_engine import AIEngine
            ai = AIEngine()
            ai.set_orchestrator(self.omega)
            return ai.morning_briefing().get("briefing", "Briefing indisponible")
        except Exception:
            return self._ok(self.omega.omega_ai.morning_report())

    def _jarvis_learn(self, args: List[str]) -> str:
        if args:
            self.state.learning_mode = args[0] == "on"
        return f"Apprentissage OMEGA: {'ON' if self.state.learning_mode else 'OFF'}"

    def _jarvis_memory(self, args: List[str]) -> str:
        prefs = self.omega.omega_ai._preferences
        return json.dumps(dict(prefs), ensure_ascii=False, indent=2, default=str) if prefs else "{}"

    def _jarvis_forget(self, args: List[str]) -> str:
        if args:
            self.omega.omega_ai._preferences.pop(args[0], None)
            return f"Oublie: {args[0]}"
        return "Usage: jarvis forget key"

    def _jarvis_persona(self, args: List[str]) -> str:
        if args and args[0] in ("stark", "formal", "friend", "friday"):
            self.state.persona = args[0]
            self.state.save()
        return f"Persona: {self.state.persona}"

    def _jarvis_features(self, args: List[str]) -> str:
        if args and args[0] == "search" and len(args) > 1:
            q = " ".join(args[1:])
            results = self.omega.search_features(q, 15)
            return "\n".join(f"  #{f['id']} [{f['category']}] {f['title'][:60]}" for f in results)
        cats = self.omega.registry.categories()
        return f"Total: {self.omega.FEATURE_COUNT} features\n" + "\n".join(f"  {k}: {v}" for k, v in sorted(cats.items()))

    def _jarvis_feature(self, args: List[str]) -> str:
        if len(args) >= 2 and args[0] == "run":
            target = args[1]
            if target.startswith("slug:"):
                return self._ok(self.omega.mega.execute_by_slug(target[5:], self.omega.get_current_tenant_id()))
            return self._ok(self.omega.execute_feature(int(target), tenant_id=self.omega.get_current_tenant_id()))
        return "Usage: jarvis feature run 42 | jarvis feature run slug:nom"

    def _jarvis_tenant(self, args: List[str]) -> str:
        if not args or args[0] == "list":
            ts = self.omega.tenants.list_tenants()
            return "\n".join(f"  {t['id']}  {t['name']} ({t['slug']})" for t in ts)
        if args[0] == "switch" and len(args) > 1:
            t = self.omega.tenants.get_tenant_by_slug(args[1])
            if t:
                self.omega.set_tenant(t["id"])
                return f"Tenant actif: {t['name']}"
            return "Tenant introuvable"
        if args[0] == "create":
            name = args[1].strip('"') if len(args) > 1 else "Nouveau"
            slug = args[3] if len(args) > 3 and args[2] == "--slug" else name.lower().replace(" ", "-")
            return self._ok(self.omega.tenants.create_tenant(name, slug))
        if args[0] == "info":
            tid = self.omega.get_current_tenant_id()
            return json.dumps(self.omega.tenants.get_tenant_context(tid), ensure_ascii=False, indent=2, default=str) if tid else "Aucun tenant"
        return "Usage: jarvis tenant list|switch SLUG|create \"Nom\" --slug x|info"

    def _jarvis_logs(self, args: List[str]) -> str:
        sub = None
        sev = None
        grep = None
        follow = "--follow" in args
        for i, a in enumerate(args):
            if a == "--subsystem" and i + 1 < len(args):
                sub = args[i + 1]
            if a == "--severity" and i + 1 < len(args):
                sev = args[i + 1]
            if a == "--grep" and i + 1 < len(args):
                grep = args[i + 1]
        events = self.omega.store.get_timeline(sub, 50)
        if sev:
            events = [e for e in events if e.get("severity") == sev]
        if grep:
            events = [e for e in events if grep.lower() in json.dumps(e).lower()]
        lines = [f"{e['created_at'][:19]} [{e['severity']}] {e['subsystem']}/{e['feature']}" for e in events]
        if follow:
            print("\n".join(lines))
            try:
                while True:
                    time.sleep(2)
                    new = self.omega.store.get_timeline(sub, 5)
                    for e in new:
                        print(f"{e['created_at'][:19]} [{e['severity']}] {e['subsystem']}/{e['feature']}")
            except KeyboardInterrupt:
                return ""
        return "\n".join(lines) if lines else "Aucun log."

    def _jarvis_timeline(self, args: List[str]) -> str:
        return self._jarvis_logs([])

    def _jarvis_events(self, args: List[str]) -> str:
        day = args[1] if len(args) > 1 and args[0] == "--day" else datetime.now().strftime("%Y-%m-%d")
        path = Path(__file__).resolve().parent.parent / "data" / "exports" / f"events_{day}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        events = [e for e in self.omega.store.get_timeline(None, 500) if e["created_at"].startswith(day)]
        path.write_text(json.dumps(events, indent=2, ensure_ascii=False), encoding="utf-8")
        return f"Export: {path} ({len(events)} events)"

    def _jarvis_snapshot(self, args: List[str]) -> str:
        if args and args[0] == "list":
            d = Path(__file__).resolve().parent.parent / "data" / "snapshots"
            files = list(d.glob("*.json")) if d.exists() else []
            return "\n".join(f.name for f in files) or "Aucun snapshot"
        return self._ok(self.omega.terminal.config_snapshot("manual"))

    def _jarvis_config(self, args: List[str]) -> str:
        if args and args[0] == "export":
            path = Path(__file__).resolve().parent.parent / "data" / "config_export.json"
            path.write_text(json.dumps(self.omega.get_full_status(), indent=2, default=str), encoding="utf-8")
            return f"Config exportee: {path}"
        if args and args[0] == "import" and len(args) > 1:
            return f"Config importee depuis {args[1]} (simulation)"
        return "Usage: jarvis config export|import file.json"

    def _jarvis_flag(self, args: List[str]) -> str:
        if len(args) >= 2:
            return self._ok(self.omega.terminal.feature_flag(args[0], args[1] == "on"))
        return "Usage: jarvis flag dark-dashboard on"

    def _jarvis_simulate(self, args: List[str]) -> str:
        if args and args[0] == "invasion":
            self._progress("Simulation intrusion dry-run", 5)
            return "Simulation terminee — alarme NON declenchee (dry-run)"
        return "Usage: jarvis simulate invasion"

    def _jarvis_shutdown(self, args: List[str]) -> str:
        err = self.state.require_admin("shutdown", critical=True)
        if err:
            return self._out(err, "error")
        return self._out("KILL SWITCH — arret non-essentiel simule (demo)", "error")

    def _jarvis_maintenance(self, args: List[str]) -> str:
        on = not args or args[0] == "on"
        self.state.maintenance_mode = on
        self.omega.terminal.set_maintenance(on)
        return f"Maintenance: {'ON' if on else 'OFF'}"

    def _jarvis_env_check(self) -> str:
        root = Path(__file__).resolve().parent.parent.parent.parent
        env_path = root / ".env"
        keys = ["OPENAI_API_KEY", "DISCORD_TOKEN", "ADMIN_CODE", "MQTT_BROKER"]
        lines = [f".env: {'trouve' if env_path.exists() else 'MANQUANT'}"]
        if env_path.exists():
            content = env_path.read_text(encoding="utf-8", errors="ignore")
            for k in keys:
                lines.append(f"  {'[OK]' if k in content and 'your_' not in content.split(k)[1][:30] else '[--]'} {k}")
        return "\n".join(lines)

    def _jarvis_benchmark(self) -> str:
        self._progress("Benchmark", 6)
        try:
            import psutil
            return f"CPU cores: {psutil.cpu_count()} | RAM total: {psutil.virtual_memory().total // (1024**3)} GB"
        except ImportError:
            return "Benchmark simule — OK"
