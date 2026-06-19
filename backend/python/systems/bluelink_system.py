"""📲 BLUELINK - 15 bluetooth/geolocation features."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .base import SubsystemBase


class BluelinkSystem(SubsystemBase):
    NAME = "BLUELINK"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._zones: Dict[str, Dict] = {}
        self._devices: Dict[str, Dict] = {}
        self._profiles: Dict[str, Dict] = {}
        self._guest_passes: List[Dict] = []

    # 161 - Auto unlock on arrival
    def auto_unlock_arrival(self, device_mac: str, in_home_zone: bool) -> Dict:
        if in_home_zone:
            return self._emit("auto_unlock", {"device": device_mac, "unlocked": True, "lights": "on"})
        return self._emit("auto_unlock", {"device": device_mac, "unlocked": False})

    # 162 - Auto off on departure
    def auto_off_departure(self, last_device_left: bool) -> Dict:
        if last_device_left:
            return self._emit("auto_off_departure", {"all_off": True, "alarm": "arm", "hvac": "eco"})
        return self._emit("auto_off_departure", {"all_off": False})

    # 163 - BLE tag tracking
    def track_ble_tag(self, tag_id: str, item: str) -> Dict:
        self._devices[tag_id] = {"item": item, "last_seen": datetime.now().isoformat()}
        return self._emit("ble_tracking", {"tag_id": tag_id, "item": item, "location": "salon"})

    # 164 - Forgot phone alert
    def forgot_phone_alert(self, phone_mac: str, leaving_home: bool) -> Dict:
        alert = leaving_home
        return self._emit("forgot_phone", {"phone_mac": phone_mac, "alert": alert}, "MEDIUM" if alert else "INFO")

    # 165 - Zones
    def define_zone(self, name: str, lat: float, lon: float, radius_m: int) -> Dict:
        self._zones[name] = {"lat": lat, "lon": lon, "radius_m": radius_m}
        return self._emit("geofence_zone", {"name": name, "radius_m": radius_m})

    # 166 - Trip history local
    def trip_history(self, user_id: str, limit: int = 10) -> Dict:
        trips = [{"from": "home", "to": "work", "duration_min": 25} for _ in range(min(limit, 3))]
        return self._emit("trip_history", {"user_id": user_id, "trips": trips, "privacy": "local_only"})

    # 167 - Apple Watch visitor
    def detect_watch_visitor(self, watch_id: str, known: bool) -> Dict:
        return self._emit("watch_visitor", {"watch_id": watch_id, "known": known, "type": "visitor" if not known else "resident"})

    # 168 - Coloc profiles
    def add_coloc_profile(self, name: str, device_mac: str) -> Dict:
        self._profiles[name] = {"mac": device_mac, "type": "coloc"}
        return self._emit("coloc_profile", {"name": name, "device_mac": device_mac})

    # 169 - Life360 / OwnTracks
    def integrate_location_app(self, app: str, webhook_url: str) -> Dict:
        supported = app.lower() in ("life360", "owntracks", "homeassistant")
        return self._emit("location_app", {"app": app, "webhook": webhook_url, "supported": supported})

    # 170 - Garage on approach
    def garage_on_approach(self, distance_m: float) -> Dict:
        open_garage = distance_m < 100
        return self._emit("garage_approach", {"distance_m": distance_m, "garage_opening": open_garage})

    # 171 - Presence without GPS
    def presence_wifi_ble(self, wifi_connected: bool, ble_near: bool) -> Dict:
        present = wifi_connected or ble_near
        return self._emit("presence_hybrid", {"present": present, "wifi": wifi_connected, "ble": ble_near})

    # 172 - Guest pass
    def create_guest_pass(self, guest_name: str, hours: int = 24) -> Dict:
        expires = (datetime.now() + timedelta(hours=hours)).isoformat()
        code = f"GUEST-{guest_name[:3].upper()}-{hours}H"
        self._guest_passes.append({"name": guest_name, "code": code, "expires": expires})
        return self._emit("guest_pass", {"guest": guest_name, "code": code, "expires": expires})

    # 173 - Child geofence alert
    def child_geofence_alert(self, child_id: str, zone: str, inside: bool) -> Dict:
        alert = not inside and zone == "home"
        return self._emit("child_geofence", {"child_id": child_id, "zone": zone, "inside": inside, "alert": alert}, "CRITICAL" if alert else "INFO")

    # 174 - ETA vocal
    def estimate_eta(self, destination: str, minutes: int) -> Dict:
        return self._emit("eta_estimate", {"destination": destination, "eta_minutes": minutes, "voice": f"Vous serez à {destination} dans {minutes} minutes."})

    # 175 - BLE + camera correlation
    def correlate_ble_camera(self, ble_mac: str, camera_face: str) -> Dict:
        identity = self._profiles.get(ble_mac, {}).get("name", camera_face)
        return self._emit("ble_camera_correlation", {"ble_mac": ble_mac, "camera_face": camera_face, "identity": identity})

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["zones"] = len(self._zones)
        base["tracked_tags"] = len(self._devices)
        base["profiles"] = len(self._profiles)
        return base
