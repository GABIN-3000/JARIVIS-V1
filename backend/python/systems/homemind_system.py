"""🏠 HOMEMIND - 25 domotics features."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from .base import SubsystemBase


class HomemindSystem(SubsystemBase):
    NAME = "HOMEMIND"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._active_scene: str = "normal"
        self._routines: Dict[str, Dict] = {}
        self._mqtt_connected = False

    def _activate_scene(self, name: str, devices: Dict) -> Dict:
        self._active_scene = name
        return self._emit(f"scene_{name}", {"scene": name, "devices": devices})

    # 136 - Cinema
    def scene_cinema(self) -> Dict:
        return self._activate_scene("cinema", {"lights": "dim_10", "tv": "on", "blinds": "closed", "sound": "surround"})

    # 137 - Progressive wake
    def scene_wake_up(self) -> Dict:
        return self._activate_scene("wake_up", {"lights": "ramp_30min", "voice": "briefing", "coffee": "start"})

    # 138 - Child sleep
    def scene_child_sleep(self) -> Dict:
        return self._activate_scene("child_sleep", {"nightlight": "on", "story": "play", "door_lock": "child_safe"})

    # 139 - Departure routine
    def routine_departure(self) -> Dict:
        return self._emit("routine_departure", {"lights": "off", "alarm": "arm", "blinds": "close", "hvac": "eco"})

    # 140 - Arrival routine
    def routine_arrival(self) -> Dict:
        return self._emit("routine_arrival", {"lights": "welcome", "temp": 21, "music": "playlist_home"})

    # 141 - Party mode
    def scene_party(self) -> Dict:
        return self._activate_scene("party", {"lights": "sync_beat", "speakers": "all", "color": "dynamic"})

    # 142 - Room and activity groups
    def create_group(self, name: str, devices: List[str], group_type: str = "room") -> Dict:
        return self._emit("device_group", {"name": name, "devices": devices, "type": group_type})

    # 143 - Window open HVAC off
    def window_hvac_automation(self, window_open: bool) -> Dict:
        if window_open:
            return self._emit("window_hvac", {"hvac": "off", "reason": "window_open"}, "MEDIUM")
        return self._emit("window_hvac", {"hvac": "auto"})

    # 144 - Bathroom humidity
    def bathroom_dehumidifier(self, humidity_pct: float) -> Dict:
        on = humidity_pct > 70
        return self._emit("bathroom_humidity", {"humidity": humidity_pct, "dehumidifier": on})

    # 145 - Rain close blinds
    def rain_close_blinds(self, rain_forecast: bool) -> Dict:
        if rain_forecast:
            return self._emit("rain_blinds", {"blinds": "closed", "forecast": "rain"})
        return self._emit("rain_blinds", {"action": "none"})

    # 146 - Sun-based outdoor lights
    def sun_outdoor_lights(self, sunrise: str, sunset: str) -> Dict:
        return self._emit("sun_lights", {"sunrise_off": sunrise, "sunset_on": sunset})

    # 147 - Guest mode
    def guest_mode(self, enabled: bool) -> Dict:
        return self._emit("guest_mode", {"enabled": enabled, "disabled_sensors": ["bedroom_motion", "bathroom_camera"] if enabled else []})

    # 148 - Night path lighting
    def night_path_lights(self, motion_detected: bool) -> Dict:
        return self._emit("night_path", {"path_lights": motion_detected, "brightness": 15 if motion_detected else 0})

    # 149 - Home Assistant / MQTT
    def connect_mqtt(self, broker: str = "localhost:1883") -> Dict:
        self._mqtt_connected = True
        return self._emit("mqtt_integration", {"broker": broker, "connected": True, "protocols": ["MQTT", "Home Assistant"]})

    # 150 - Hue / Zigbee
    def integrate_hue_zigbee(self, bridge_ip: str) -> Dict:
        return self._emit("hue_zigbee", {"bridge": bridge_ip, "protocols": ["Philips Hue", "IKEA Tradfri", "Zigbee2MQTT"]})

    # 151 - Work from home
    def scene_work(self) -> Dict:
        return self._activate_scene("work", {"office_light": "focus", "dnd": True, "temp": 20})

    # 152 - Sport scene
    def scene_sport(self) -> Dict:
        return self._activate_scene("sport", {"music": "workout", "lights": "energetic", "temp": 18})

    # 153 - Visual no-code rules
    def create_visual_rule(self, rule: Dict) -> Dict:
        rule_id = f"RULE-{len(self._routines)}"
        self._routines[rule_id] = rule
        return self._emit("visual_rule", {"rule_id": rule_id, "rule": rule})

    # 154 - Shareable scene templates
    def export_scene_template(self, scene_name: str) -> Dict:
        return self._emit("scene_template", {"scene": scene_name, "export_path": f"data/templates/{scene_name}.json", "shareable": True})

    # 155 - Seasonal mode
    def seasonal_mode(self, season: str) -> Dict:
        modes = {"noel": {"lights": "warm_red_green"}, "ete": {"hvac": "cool", "blinds": "reflect"}, "hiver": {"hvac": "warm"}}
        return self._emit("seasonal_mode", {"season": season, "settings": modes.get(season, {})})

    # 156 - Plant watering
    def plant_watering(self, soil_moisture_pct: float) -> Dict:
        water = soil_moisture_pct < 30
        return self._emit("plant_watering", {"moisture": soil_moisture_pct, "water": water})

    # 157 - Aquarium
    def aquarium_automation(self, feed_time: str = "08:00") -> Dict:
        return self._emit("aquarium", {"light_schedule": "10h-22h", "feed_time": feed_time})

    # 158 - Baby monitor
    def baby_monitor(self, motion: bool, sound_db: float) -> Dict:
        alert = sound_db > 60 or motion
        return self._emit("baby_monitor", {"motion": motion, "sound_db": sound_db, "alert": alert}, "HIGH" if alert else "INFO")

    # 159 - Multi-home sync
    def multi_home_sync(self, homes: List[str]) -> Dict:
        return self._emit("multi_home_sync", {"homes": homes, "synced": True})

    # 160 - Power outage scene
    def power_outage_scene(self, on_battery: bool) -> Dict:
        return self._emit("power_outage", {"ups_active": on_battery, "notifications": True, "essential_only": True}, "HIGH" if on_battery else "INFO")

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["active_scene"] = self._active_scene
        base["mqtt"] = self._mqtt_connected
        base["rules"] = len(self._routines)
        return base
