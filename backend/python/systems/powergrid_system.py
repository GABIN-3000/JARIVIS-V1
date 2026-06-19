"""⚡ POWERGRID - 20 energy features."""

from __future__ import annotations

import random
from datetime import datetime
from typing import Any, Dict, List

from .base import SubsystemBase


class PowergridSystem(SubsystemBase):
    NAME = "POWERGRID"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._rate_kwh = 0.1742  # EDF tarif base 2024 approx
        self._monthly_kwh = 350.0
        self._budget_eur = 80.0
        self._room_consumption: Dict[str, float] = {}
        self._solar_enabled = False

    # 46 - Bill prediction
    def predict_monthly_bill(self, provider: str = "EDF") -> Dict:
        predicted = round(self._monthly_kwh * self._rate_kwh, 2)
        return self._emit("bill_prediction", {"provider": provider, "predicted_eur": predicted, "kwh": self._monthly_kwh})

    # 47 - Forgotten devices
    def detect_forgotten_devices(self, devices: List[Dict]) -> Dict:
        forgotten = [d for d in devices if d.get("active") and d.get("idle_hours", 0) > 2]
        return self._emit("forgotten_devices", {"devices": forgotten, "count": len(forgotten)})

    # 48 - Eco mode away
    def eco_mode_away(self, nobody_home: bool) -> Dict:
        if nobody_home:
            return self._emit("eco_mode_away", {"heating_reduction_pct": 30, "lights_off": True})
        return self._emit("eco_mode_away", {"active": False})

    # 49 - Room consumption realtime
    def room_consumption_realtime(self, room: str, watts: float) -> Dict:
        self._room_consumption[room] = watts
        return self._emit("room_consumption", {"room": room, "watts": watts, "all_rooms": self._room_consumption})

    # 50 - Month comparison
    def compare_months(self, month_n: float, month_n1: float) -> Dict:
        diff_pct = round((month_n - month_n1) / max(month_n1, 1) * 100, 1)
        return self._emit("month_comparison", {"current": month_n, "previous": month_n1, "diff_pct": diff_pct})

    # 51 - Consumption spike alert
    def consumption_spike_alert(self, current_watts: float, baseline_watts: float) -> Dict:
        spike = current_watts > baseline_watts * 1.5
        return self._emit("consumption_spike", {"current": current_watts, "baseline": baseline_watts, "spike": spike}, "HIGH" if spike else "INFO")

    # 52 - Off-peak scheduling
    def schedule_off_peak(self, device: str, start_hour: int = 2) -> Dict:
        return self._emit("off_peak_schedule", {"device": device, "start_hour": start_hour, "tariff": "heures_creuses"})

    # 53 - Eco score gamification
    def daily_eco_score(self) -> Dict:
        score = random.randint(60, 98)
        badges = ["Éco-Warrior"] if score > 90 else []
        return self._emit("eco_score", {"score": score, "badges": badges, "level": score // 20})

    # 54 - Solar integration
    def solar_battery_status(self, production_kw: float = 2.5, battery_pct: float = 78) -> Dict:
        self._solar_enabled = True
        return self._emit("solar_integration", {"production_kw": production_kw, "battery_pct": battery_pct, "grid_export_kw": max(0, production_kw - 1.2)})

    # 55 - EV smart charging
    def ev_smart_charge(self, battery_pct: float, off_peak: bool) -> Dict:
        charge_rate = 7.4 if off_peak else 3.6
        return self._emit("ev_smart_charge", {"battery_pct": battery_pct, "charge_rate_kw": charge_rate, "off_peak": off_peak})

    # 56 - Phantom load detection
    def detect_phantom_load(self, standby_watts: float) -> Dict:
        detected = standby_watts > 15
        return self._emit("phantom_load", {"standby_watts": standby_watts, "detected": detected, "estimated_waste_eur_year": round(standby_watts * 0.15 * 8760 / 1000 * self._rate_kwh, 2)})

    # 57 - Savings recommendations
    def savings_recommendations(self) -> Dict:
        recs = [
            {"device": "TV salon", "savings_eur_year": 45},
            {"device": "Box internet", "savings_eur_year": 28},
            {"device": "Chauffe-eau", "savings_eur_year": 120},
        ]
        return self._emit("savings_recommendations", {"recommendations": recs})

    # 58 - Cost per hour dashboard
    def cost_per_hour_live(self) -> Dict:
        watts = sum(self._room_consumption.values()) or random.uniform(200, 800)
        cost = round(watts / 1000 * self._rate_kwh, 4)
        return self._emit("cost_per_hour", {"watts": watts, "cost_eur_per_hour": cost})

    # 59 - Blackout mode
    def blackout_mode(self, grid_overload: bool) -> Dict:
        if grid_overload:
            return self._emit("blackout_mode", {"non_essential_off": True, "essential_only": ["frigo", "router", "alarm"]}, "HIGH")
        return self._emit("blackout_mode", {"active": False})

    # 60 - Linky/Shelly/Emporia
    def smart_meter_integration(self, brand: str, reading_kwh: float) -> Dict:
        supported = brand.lower() in ("linky", "shelly", "emporia")
        return self._emit("smart_meter", {"brand": brand, "reading_kwh": reading_kwh, "supported": supported})

    # 61 - Carbon report
    def carbon_report(self, kwh: float = None) -> Dict:
        kwh = kwh or self._monthly_kwh
        co2_kg = round(kwh * 0.056, 2)  # factor FR approx
        return self._emit("carbon_report", {"kwh": kwh, "co2_kg": co2_kg})

    # 62 - Water heater preheat
    def water_heater_preheat(self, shower_time: str = "07:30") -> Dict:
        return self._emit("water_heater_preheat", {"shower_time": shower_time, "preheat_start": "07:00", "duration_min": 30})

    # 63 - HVAC window open
    def hvac_window_conflict(self, window_open: bool, hvac_on: bool) -> Dict:
        conflict = window_open and hvac_on
        if conflict:
            return self._emit("hvac_window_conflict", {"action": "hvac_off", "window_open": True}, "MEDIUM")
        return self._emit("hvac_window_conflict", {"conflict": False})

    # 64 - Budget alerts
    def budget_alert(self, spent_eur: float) -> Dict:
        pct = round(spent_eur / self._budget_eur * 100, 1)
        level = "CRITICAL" if pct >= 100 else "HIGH" if pct >= 80 else "INFO"
        return self._emit("budget_alert", {"spent_eur": spent_eur, "budget_eur": self._budget_eur, "pct": pct}, level)

    # 65 - Fiscal export
    def export_fiscal_data(self, year: int = None) -> Dict:
        year = year or datetime.now().year
        path = f"data/exports/energy_fiscal_{year}.csv"
        return self._emit("fiscal_export", {"year": year, "path": path, "rows": 12})

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["monthly_kwh"] = self._monthly_kwh
        base["solar"] = self._solar_enabled
        return base
