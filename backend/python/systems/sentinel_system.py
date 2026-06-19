"""🛡️ SENTINEL - 25 security features."""

from __future__ import annotations

import random
from datetime import datetime, time
from typing import Any, Dict, List, Optional

from .base import SubsystemBase


class SentinelSystem(SubsystemBase):
    NAME = "SENTINEL"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._armed = False
        self._vacation_partial = False
        self._known_visitors: List[str] = []
        self._entry_log: List[Dict] = []
        self._daily_score = 100
        self._child_alone_mode = False

    # 1 - Fall detection
    def detect_fall(self, location: str, camera_id: str, sensor_triggered: bool = True) -> Dict:
        return self._emit("fall_detection", {"location": location, "camera_id": camera_id, "sensor": sensor_triggered}, "CRITICAL")

    # 2 - Empty house presence simulation
    def start_presence_simulation(self, duration_hours: int = 8) -> Dict:
        self._state["presence_simulation"] = {"active": True, "until": duration_hours}
        lights = [f"light_{i}" for i in range(1, random.randint(3, 8))]
        schedule = [{"time": f"{h:02d}:00", "action": random.choice(["on", "dim", "off"])} for h in range(18, 23)]
        return self._emit("empty_house_simulation", {"lights": lights, "schedule": schedule})

    # 3 - Auto lock at midnight
    def schedule_midnight_lock(self) -> Dict:
        self._state["midnight_lock"] = True
        return self._emit("midnight_auto_lock", {"scheduled": "00:00", "doors": ["front", "back", "garage"]})

    # 4 - SMS/Telegram alerts
    def send_intrusion_alert(self, channel: str = "telegram", message: str = "Intrusion détectée") -> Dict:
        return self._emit("intrusion_alert", {"channel": channel, "message": message, "sent": True}, "CRITICAL")

    # 5 - Daily security score
    def get_daily_security_score(self) -> Dict:
        recommendations = []
        if self._daily_score < 90:
            recommendations.append("Vérifier les fenêtres ouvertes")
        if not self._armed:
            recommendations.append("Activer l'alarme avant de partir")
        return self._emit("daily_security_score", {"score": self._daily_score, "recommendations": recommendations})

    # 6 - Open window before leaving
    def check_windows_before_departure(self, windows: List[Dict]) -> Dict:
        open_windows = [w["name"] for w in windows if w.get("open")]
        if open_windows:
            return self._emit("open_window_alert", {"open": open_windows, "block_departure": True}, "HIGH")
        return self._emit("open_window_alert", {"open": [], "block_departure": False})

    # 7 - Smart siren
    def trigger_smart_siren(self, reason: str) -> Dict:
        hour = datetime.now().hour
        volume = 30 if 22 <= hour or hour < 7 else 80
        return self._emit("smart_siren", {"reason": reason, "volume": volume, "hour": hour}, "HIGH")

    # 8 - Voice panic
    def voice_panic(self, phrase: str = "JARVIS, code rouge") -> Dict:
        if "code rouge" in phrase.lower():
            return self._emit("voice_panic", {"phrase": phrase, "emergency_services_notified": True}, "CRITICAL")
        return self._emit("voice_panic", {"phrase": phrase, "ignored": True})

    # 9 - Event timeline
    def get_event_timeline(self, limit: int = 50) -> Dict:
        events = self.store.get_timeline("SENTINEL", limit)
        return {"subsystem": self.NAME, "timeline": events, "count": len(events)}

    # 10 - Smoke + open shutters
    def smoke_open_shutters(self, location: str) -> Dict:
        return self._emit("smoke_shutter_protocol", {"location": location, "shutters": "opening", "ventilation": "max"}, "CRITICAL")

    # 11 - Gas shutoff
    def gas_emergency_shutoff(self, location: str) -> Dict:
        return self._emit("gas_shutoff", {"location": location, "valve": "closed", "fire_dept_alert": True}, "CRITICAL")

    # 12 - Water leak main valve
    def water_leak_shutoff(self, location: str) -> Dict:
        return self._emit("water_main_shutoff", {"location": location, "main_valve": "closed"}, "CRITICAL")

    # 13 - Vacation partial mode
    def set_vacation_partial_mode(self, enabled: bool = True) -> Dict:
        self._vacation_partial = enabled
        return self._emit("vacation_partial_mode", {"enabled": enabled, "cameras": "active", "alarm": "off" if enabled else "on"})

    # 14 - Visitor recognition
    def recognize_visitor(self, face_id: str, name: Optional[str] = None) -> Dict:
        is_known = face_id in self._known_visitors or name in self._known_visitors
        if name and not is_known:
            self._known_visitors.append(name)
        return self._emit("visitor_recognition", {"face_id": face_id, "name": name, "known": is_known or bool(name in self._known_visitors)})

    # 15 - Geofence arm
    def geofence_arm_when_empty(self, residents_away: bool) -> Dict:
        if residents_away:
            self._armed = True
            return self._emit("geofence_arm", {"armed": True, "reason": "all_residents_away"})
        return self._emit("geofence_arm", {"armed": False, "reason": "residents_present"})

    # 16 - 2FA disarm
    def disarm_with_2fa(self, code: str, token: str) -> Dict:
        valid = code == "0000" and len(token) >= 6
        if valid:
            self._armed = False
        return self._emit("disarm_2fa", {"success": valid, "armed": self._armed})

    # 17 - Glass break audio
    def detect_glass_break_audio(self, location: str, frequency_peak_hz: float) -> Dict:
        detected = frequency_peak_hz > 3000
        sev = "CRITICAL" if detected else "INFO"
        return self._emit("glass_break_audio", {"location": location, "detected": detected, "peak_hz": frequency_peak_hz}, sev)

    # 18 - Remote lock Discord
    def remote_lock_discord(self, user_id: str, action: str = "lock") -> Dict:
        return self._emit("discord_remote_lock", {"user_id": user_id, "action": action, "success": True})

    # 19 - Weekly entry report
    def weekly_entry_report(self) -> Dict:
        return self._emit("weekly_entry_report", {"entries": len(self._entry_log), "exits": len(self._entry_log), "report": self._entry_log[-20:]})

    # 20 - Smart lock integration
    def control_smart_lock(self, brand: str, lock_id: str, action: str) -> Dict:
        supported = brand.lower() in ("nuki", "yale", "august", "danalock")
        return self._emit("smart_lock", {"brand": brand, "lock_id": lock_id, "action": action, "supported": supported})

    # 21 - Forced door vibration
    def detect_forced_door(self, location: str, vibration_level: float) -> Dict:
        detected = vibration_level > 0.7
        return self._emit("forced_door_vibration", {"location": location, "detected": detected, "level": vibration_level}, "CRITICAL" if detected else "INFO")

    # 22 - Child alone mode
    def set_child_alone_mode(self, enabled: bool, child_name: str = "") -> Dict:
        self._child_alone_mode = enabled
        rules = ["no_open_door", "camera_living_on", "parent_alert_on_motion"] if enabled else []
        return self._emit("child_alone_mode", {"enabled": enabled, "child": child_name, "rules": rules})

    # 23 - Garage door timeout
    def garage_door_timeout(self, open_minutes: float) -> Dict:
        alert = open_minutes > 5
        return self._emit("garage_door_timeout", {"open_minutes": open_minutes, "alert": alert}, "HIGH" if alert else "INFO")

    # 24 - Weapon detection
    def detect_weapon(self, camera_id: str, confidence: float) -> Dict:
        detected = confidence > 0.75
        return self._emit("weapon_detection", {"camera_id": camera_id, "confidence": confidence, "detected": detected}, "CRITICAL" if detected else "INFO")

    # 25 - Fire protocol
    def fire_emergency_protocol(self, location: str) -> Dict:
        return self._emit("fire_protocol", {
            "location": location,
            "emergency_lights": "ON",
            "voice_route": "Sortez par la porte principale, puis point de rassemblement jardin",
            "shutters": "open",
            "sprinklers": "activated",
        }, "CRITICAL")

    def arm(self) -> Dict:
        self._armed = True
        return self._emit("arm", {"armed": True})

    def disarm(self, code: str) -> Dict:
        if code == "0000":
            self._armed = False
        return self._emit("disarm", {"armed": self._armed, "success": code == "0000"})

    def log_entry(self, person: str, direction: str) -> Dict:
        entry = {"person": person, "direction": direction, "time": datetime.now().isoformat()}
        self._entry_log.append(entry)
        return self._emit("entry_log", entry)

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["armed"] = self._armed
        base["daily_score"] = self._daily_score
        base["vacation_partial"] = self._vacation_partial
        return base
