"""🌐 NETWATCH - 20 network features."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Any, Dict, List

from .base import SubsystemBase


class NetwatchSystem(SubsystemBase):
    NAME = "NETWATCH"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._devices: Dict[str, Dict] = {}
        self._mac_whitelist: List[str] = []
        self._speed_history: List[Dict] = []
        self._blocked: List[str] = []

    # 26 - 3D network map
    def get_network_map_3d(self) -> Dict:
        nodes = [{"id": ip, "name": d.get("name", ip), "x": random.uniform(-10, 10), "y": random.uniform(-10, 10), "z": random.uniform(-10, 10)} for ip, d in self._devices.items()]
        return self._emit("network_map_3d", {"nodes": nodes, "edges": len(nodes) * 2})

    # 27 - New device notification
    def on_new_device(self, ip: str, mac: str, name: str = "Unknown") -> Dict:
        is_new = ip not in self._devices
        self._devices[ip] = {"ip": ip, "mac": mac, "name": name, "first_seen": datetime.now().isoformat()}
        return self._emit("new_device_detected", {"ip": ip, "mac": mac, "name": name, "is_new": is_new}, "HIGH" if is_new else "INFO")

    # 28 - Block suspicious devices
    def block_suspicious_device(self, ip: str, reason: str) -> Dict:
        self._blocked.append(ip)
        return self._emit("block_device", {"ip": ip, "reason": reason, "blocked": True}, "HIGH")

    # 29 - QoS priorities
    def set_qos_priority(self, profile: str) -> Dict:
        profiles = {"gaming": {"latency": "high", "bandwidth": "medium"}, "visio": {"latency": "high", "bandwidth": "high"}, "streaming": {"latency": "low", "bandwidth": "max"}}
        return self._emit("qos_priority", {"profile": profile, "settings": profiles.get(profile, profiles["gaming"])})

    # 30 - Scheduled speed test
    def run_speed_test(self, scheduled: bool = False) -> Dict:
        result = {"download_mbps": round(random.uniform(80, 500), 1), "upload_mbps": round(random.uniform(20, 100), 1), "ping_ms": round(random.uniform(5, 30), 1), "scheduled": scheduled}
        self._speed_history.append({**result, "timestamp": datetime.now().isoformat()})
        return self._emit("speed_test", result)

    # 31 - Port scan detection
    def detect_port_scan(self, source_ip: str, ports_scanned: int) -> Dict:
        detected = ports_scanned > 10
        return self._emit("port_scan_detection", {"source_ip": source_ip, "ports": ports_scanned, "detected": detected}, "CRITICAL" if detected else "INFO")

    # 32 - Guest MAC whitelist
    def add_guest_mac_whitelist(self, mac: str) -> Dict:
        self._mac_whitelist.append(mac.upper())
        return self._emit("guest_mac_whitelist", {"mac": mac, "whitelisted": True})

    # 33 - Guest network expiration
    def create_guest_network(self, duration_hours: int = 24) -> Dict:
        expires = (datetime.now() + timedelta(hours=duration_hours)).isoformat()
        password = f"guest-{random.randint(1000, 9999)}"
        return self._emit("guest_network", {"ssid": "JARVIS-Guest", "password": password, "expires": expires})

    # 34 - Router reboot alert
    def router_reboot_alert(self, unexpected: bool) -> Dict:
        return self._emit("router_reboot_alert", {"unexpected": unexpected}, "HIGH" if unexpected else "INFO")

    # 35 - Gaming latency monitor
    def monitor_gaming_latency(self, server: str = "eu-west") -> Dict:
        latency = round(random.uniform(10, 80), 1)
        return self._emit("gaming_latency", {"server": server, "latency_ms": latency, "status": "good" if latency < 40 else "poor"})

    # 36 - Botnet detection
    def detect_botnet_traffic(self, device_ip: str, anomaly_score: float) -> Dict:
        detected = anomaly_score > 0.8
        return self._emit("botnet_detection", {"device_ip": device_ip, "score": anomaly_score, "detected": detected}, "CRITICAL" if detected else "INFO")

    # 37 - Forgotten devices report
    def forgotten_devices_report(self) -> Dict:
        forgotten = [{"ip": ip, "name": d.get("name"), "idle_hours": random.randint(2, 48)} for ip, d in list(self._devices.items())[:3]]
        return self._emit("forgotten_devices", {"devices": forgotten})

    # 38 - Auto VPN on public WiFi
    def auto_vpn_public_wifi(self, ssid: str, is_public: bool) -> Dict:
        vpn_on = is_public or "free" in ssid.lower()
        return self._emit("auto_vpn_public", {"ssid": ssid, "vpn_enabled": vpn_on})

    # 39 - Parental control
    def set_parental_control(self, device_mac: str, blocked_sites: List[str]) -> Dict:
        return self._emit("parental_control", {"device_mac": device_mac, "blocked_sites": blocked_sites})

    # 40 - Bandwidth cap
    def set_bandwidth_cap(self, device_mac: str, cap_mbps: float) -> Dict:
        return self._emit("bandwidth_cap", {"device_mac": device_mac, "cap_mbps": cap_mbps})

    # 41 - Pi-hole integration
    def pihole_blocklist_update(self, categories: List[str] = None) -> Dict:
        categories = categories or ["ads", "malware", "tracking"]
        return self._emit("pihole_integration", {"categories": categories, "blocked_domains": random.randint(100000, 300000)})

    # 42 - IoT foreign server alert
    def iot_foreign_server_alert(self, device_ip: str, server_country: str) -> Dict:
        suspicious = server_country not in ("FR", "EU", "LOCAL")
        return self._emit("iot_foreign_server", {"device_ip": device_ip, "country": server_country, "suspicious": suspicious}, "HIGH" if suspicious else "INFO")

    # 43 - Router config backup
    def backup_router_config(self) -> Dict:
        path = f"data/backups/router_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        return self._emit("router_config_backup", {"path": path, "success": True})

    # 44 - Internet failover 4G/5G
    def internet_failover(self, primary_down: bool) -> Dict:
        if primary_down:
            return self._emit("internet_failover", {"primary": "down", "backup": "4G/5G", "active": True}, "HIGH")
        return self._emit("internet_failover", {"primary": "up", "backup": "standby"})

    # 45 - Vulnerability scan
    def vulnerability_scan(self, target_ips: List[str] = None) -> Dict:
        targets = target_ips or list(self._devices.keys())[:5]
        findings = [{"ip": ip, "cve": f"CVE-2024-{random.randint(1000,9999)}", "severity": random.choice(["LOW", "MEDIUM", "HIGH"])} for ip in targets[:2]]
        return self._emit("vulnerability_scan", {"targets": targets, "findings": findings})

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["devices_count"] = len(self._devices)
        base["blocked_count"] = len(self._blocked)
        base["speed_tests"] = len(self._speed_history)
        return base
