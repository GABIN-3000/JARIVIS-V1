"""🎤 VOX - 20 voice features."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from .base import SubsystemBase


class VoxSystem(SubsystemBase):
    NAME = "VOX"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._wake_word = "JARVIS"
        self._context: List[Dict] = []
        self._reminders: List[Dict] = []
        self._command_history: List[str] = []
        self._custom_skills: Dict[str, str] = {}
        self._child_mode = False

    # 91 - Custom wake word
    def set_wake_word(self, word: str) -> Dict:
        self._wake_word = word.upper()
        return self._emit("wake_word", {"wake_word": self._wake_word})

    def check_wake_word(self, text: str) -> bool:
        return self._wake_word.lower() in text.lower()

    # 92 - Multi-turn conversation
    def process_conversation(self, user_input: str) -> Dict:
        self._context.append({"role": "user", "content": user_input, "time": datetime.now().isoformat()})
        response = self._generate_response(user_input)
        self._context.append({"role": "assistant", "content": response})
        self._command_history.append(user_input)
        return self._emit("conversation", {"input": user_input, "response": response, "turns": len(self._context)})

    def _generate_response(self, text: str) -> str:
        lower = text.lower()
        if "lumière" in lower or "light" in lower:
            return "J'allume les lumières, monsieur."
        if "sécurité" in lower or "security" in lower:
            return "Système SENTINEL opérationnel. Score: 94/100."
        if "code rouge" in lower:
            return "Protocole d'urgence activé. Les services sont alertés."
        return f"Bien reçu. Analyse en cours pour: {text[:50]}"

    # 93 - Emotion-adapted responses
    def emotion_adapted_response(self, text: str, emotion: str) -> Dict:
        tones = {"happy": "enthousiaste", "sad": "empathique", "angry": "calme", "stressed": "apaisant", "neutral": "professionnel"}
        return self._emit("emotion_response", {"emotion": emotion, "tone": tones.get(emotion, "professionnel"), "response_style": tones.get(emotion)})

    # 94 - Whisper mode
    def whisper_mode(self, enabled: bool) -> Dict:
        return self._emit("whisper_mode", {"enabled": enabled, "volume": 15 if enabled else 70, "sensitivity": "high" if enabled else "normal"})

    # 95 - Live translation
    def live_translation(self, text: str, from_lang: str, to_lang: str) -> Dict:
        return self._emit("live_translation", {"original": text, "from": from_lang, "to": to_lang, "translated": f"[{to_lang}] {text}"})

    # 96 - Voice reminders
    def set_voice_reminder(self, message: str, minutes: int) -> Dict:
        remind_at = (datetime.now() + timedelta(minutes=minutes)).isoformat()
        reminder = {"message": message, "at": remind_at, "id": f"REM-{len(self._reminders)}"}
        self._reminders.append(reminder)
        return self._emit("voice_reminder", reminder)

    # 97 - Morning briefing
    def morning_briefing(self, weather: str = "14°C, nuageux", notifications: List[str] = None) -> Dict:
        notifications = notifications or ["Aucune alerte sécurité", "Consommation -5% vs hier"]
        briefing = f"Bonjour. Météo: {weather}. {' '.join(notifications)}"
        return self._emit("morning_briefing", {"weather": weather, "notifications": notifications, "text": briefing})

    # 98 - Voice scene control
    def voice_scene_control(self, scene: str) -> Dict:
        scenes = ["cinema", "nuit", "réveil", "travail", "fête"]
        valid = scene.lower() in scenes
        return self._emit("voice_scene", {"scene": scene, "activated": valid})

    # 99 - Child mode
    def set_child_mode(self, enabled: bool) -> Dict:
        self._child_mode = enabled
        return self._emit("child_mode", {"enabled": enabled, "vocabulary": "simplified", "content_filter": enabled})

    # 100 - Iron Man TTS style
    def set_tts_profile(self, profile: str = "jarvis_classic") -> Dict:
        profiles = {"jarvis_classic": {"pitch": 0.95, "speed": 1.0, "accent": "british"}, "omega": {"pitch": 1.0, "speed": 0.9, "accent": "neutral"}}
        return self._emit("tts_profile", {"profile": profile, "settings": profiles.get(profile, profiles["jarvis_classic"])})

    # 101 - Multilingual mixed
    def parse_multilingual(self, text: str) -> Dict:
        langs = []
        if re.search(r"[àâéèêëïîôùû]", text, re.I):
            langs.append("fr")
        if re.search(r"\b(the|hello|turn)\b", text, re.I):
            langs.append("en")
        if re.search(r"\b(hola|luz)\b", text, re.I):
            langs.append("es")
        return self._emit("multilingual", {"text": text, "detected_langs": langs or ["fr"]})

    # 102 - Critical confirmation
    def critical_action_confirm(self, action: str, confirmed: bool) -> Dict:
        if not confirmed:
            return self._emit("critical_confirm", {"action": action, "executed": False, "reason": "awaiting_confirmation"})
        return self._emit("critical_confirm", {"action": action, "executed": True}, "HIGH")

    # 103 - Whisper local offline
    def whisper_offline_stt(self, audio_path: str) -> Dict:
        return self._emit("whisper_offline", {"audio_path": audio_path, "engine": "whisper-local", "text": "Commande transcrite localement", "offline": True})

    # 104 - Stress detection calm mode
    def stress_calm_mode(self, stress_level: float) -> Dict:
        activate = stress_level > 0.7
        return self._emit("stress_calm_mode", {"stress_level": stress_level, "calm_mode": activate, "lighting": "warm_dim" if activate else "normal"})

    # 105 - Dictation to notes
    def dictate_to_notes(self, text: str, destination: str = "obsidian") -> Dict:
        path = f"data/notes/{destination}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        return self._emit("dictation_notes", {"text": text, "destination": destination, "path": path})

    # 106 - Kitchen timer
    def kitchen_timer(self, minutes: int, label: str = "cuisson") -> Dict:
        return self._emit("kitchen_timer", {"minutes": minutes, "label": label, "ends_at": (datetime.now() + timedelta(minutes=minutes)).isoformat()})

    # 107 - Find keys BLE
    def find_keys(self, tag_id: str) -> Dict:
        return self._emit("find_keys", {"tag_id": tag_id, "location": "entrée", "signal_strength": -45, "found": True})

    # 108 - Deaf mode visual
    def deaf_mode_visual(self, text: str) -> Dict:
        return self._emit("deaf_mode_visual", {"text": text, "display": "screen", "subtitles": True})

    # 109 - Command history
    def get_command_history(self, limit: int = 20) -> Dict:
        return {"subsystem": self.NAME, "history": self._command_history[-limit:]}

    # 110 - Skill marketplace
    def register_custom_skill(self, trigger: str, action: str) -> Dict:
        self._custom_skills[trigger.lower()] = action
        return self._emit("custom_skill", {"trigger": trigger, "action": action, "total_skills": len(self._custom_skills)})

    def get_status(self) -> Dict[str, Any]:
        base = super().get_status()
        base["wake_word"] = self._wake_word
        base["skills"] = len(self._custom_skills)
        base["reminders_pending"] = len(self._reminders)
        return base
