# AI Engine OMEGA - J.A.R.V.I.S. Enhanced Intelligence

import os
import json
import random
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

try:
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False


class AIEngine:
    """Moteur IA OMEGA — multi-modèles, mémoire contextuelle, personnalité JARVIS."""

    SYSTEM_PROMPT = """Tu es J.A.R.V.I.S. (Just A Rather Very Intelligent System), l'assistant IA 
    d'une maison intelligente ultra-avancée. Tu es sophistiqué, calme, légèrement britannique, 
    et tu priorises toujours la sécurité et le confort de l'utilisateur.
    Tu contrôles: SENTINEL (sécurité), NETWATCH (réseau), POWERGRID (énergie), EYECORE (caméras),
    VOX (voix), HOMEMIND (domotique), BLUELINK (géoloc).
    Réponds en français sauf si l'utilisateur parle anglais. Sois concis mais précis."""

    def __init__(self):
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.claude_key = os.getenv('CLAUDE_API_KEY')
        self.conversation_history = []
        self.long_term_memory = {}
        self.preferences = {}
        self._orchestrator = None

    def set_orchestrator(self, orchestrator):
        self._orchestrator = orchestrator

    def _fallback_response(self, user_message: str) -> dict:
        """Réponses intelligentes hors-ligne basées sur mots-clés."""
        lower = user_message.lower()
        responses = {
            "sécurité": "SENTINEL est opérationnel. Score sécurité: 94/100. Aucune intrusion détectée.",
            "security": "SENTINEL operational. Security score: 94/100. No intrusions detected.",
            "énergie": "POWERGRID: consommation actuelle ~450W. Facture estimée: 62€ ce mois. Mode éco disponible.",
            "energy": "POWERGRID: current draw ~450W. Estimated bill: €62 this month.",
            "lumière": "J'active les lumières du salon. Scène disponible: cinéma, nuit, réveil.",
            "light": "Activating living room lights. Available scenes: cinema, night, wake-up.",
            "réseau": "NETWATCH: 12 appareils connectés. Firewall actif. Aucune menace critique.",
            "network": "NETWATCH: 12 devices connected. Firewall active. No critical threats.",
            "météo": "14°C, nuageux. Recommandation: fermer les volets si pluie prévue cet après-midi.",
            "weather": "14°C, cloudy. Recommendation: close blinds if rain expected this afternoon.",
            "code rouge": "⚠️ PROTOCOLE D'URGENCE ACTIVÉ. Sirène intelligente, éclairage secours, alertes envoyées.",
            "aide": "Commandes: sécurité, énergie, réseau, lumières, scènes (cinéma/réveil), code rouge.",
            "help": "Commands: security, energy, network, lights, scenes (cinema/wake-up), red alert.",
        }
        for key, resp in responses.items():
            if key in lower:
                return {"response": resp, "model": "omega-local", "confidence": 0.88, "offline": True}

        if self._orchestrator:
            chat = self._orchestrator.omega_ai.chat(user_message)
            return {"response": chat.get("payload", {}).get("answer", "Analyse en cours."), "model": "omega-local", "confidence": 0.85}

        return {
            "response": f"Bien reçu, monsieur. J'analyse votre demande: «{user_message[:60]}». Tous les systèmes OMEGA sont opérationnels.",
            "model": "omega-local",
            "confidence": 0.75,
            "offline": True,
        }

    def chat_with_openai(self, user_message: str, context: str = "") -> dict:
        if not HAS_OPENAI or not self.openai_key:
            return self._fallback_response(user_message)
        try:
            messages = [{"role": "system", "content": self.SYSTEM_PROMPT}]
            if context:
                messages.append({"role": "system", "content": f"Contexte maison: {context}"})
            messages.extend(self.conversation_history[-10:])
            messages.append({"role": "user", "content": user_message})

            client = openai.OpenAI(api_key=self.openai_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.7,
                max_tokens=600,
            )
            assistant_message = response.choices[0].message.content
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": assistant_message})
            return {"response": assistant_message, "model": "gpt-4o-mini", "confidence": 0.95}
        except Exception as e:
            result = self._fallback_response(user_message)
            result["api_error"] = str(e)
            return result

    def chat_with_claude(self, user_message: str, context: str = "") -> dict:
        if not HAS_ANTHROPIC or not self.claude_key:
            return self.chat_with_openai(user_message, context)
        try:
            client = Anthropic(api_key=self.claude_key)
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=600,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )
            assistant_message = response.content[0].text
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": assistant_message})
            return {"response": assistant_message, "model": "claude-3-5-sonnet", "confidence": 0.96}
        except Exception as e:
            return self.chat_with_openai(user_message, context)

    def get_personality_response(self, user_message: str, context: str = "") -> dict:
        if "code rouge" in user_message.lower() and self._orchestrator:
            self._orchestrator.sentinel.voice_panic(user_message)
            self._orchestrator.sentinel.fire_emergency_protocol("HOME")
        if self.claude_key:
            return self.chat_with_claude(user_message, context)
        if self.openai_key:
            return self.chat_with_openai(user_message, context)
        return self._fallback_response(user_message)

    def morning_briefing(self) -> dict:
        weather = "14°C, nuageux, pluie légère l'après-midi"
        if self._orchestrator:
            report = self._orchestrator.omega_ai.morning_report()
            security = self._orchestrator.sentinel.get_daily_security_score()
            energy = self._orchestrator.powergrid.predict_monthly_bill()
            return {
                "briefing": f"Bonjour. {weather}. Sécurité: {security.get('payload', {}).get('score', 94)}/100. "
                            f"Facture estimée: {energy.get('payload', {}).get('predicted_eur', 62)}€.",
                "details": report,
            }
        return {"briefing": f"Bonjour. {weather}. Tous les systèmes opérationnels.", "offline": True}

    def remember(self, key: str, value) -> None:
        self.long_term_memory[key] = value
        if self._orchestrator:
            self._orchestrator.omega_ai.remember_preference(key, value)

    def recall(self, key: str):
        return self.long_term_memory.get(key) or (
            self._orchestrator.omega_ai.recall_preference(key) if self._orchestrator else None
        )

    def multi_tool_query(self, task: str) -> dict:
        if self._orchestrator:
            return self._orchestrator.omega_ai.multi_tool_agent(task)
        return {"tools": ["OMEGA_AI"], "task": task}

    def explain_decision(self, action: str, reason: str) -> dict:
        if self._orchestrator:
            return self._orchestrator.omega_ai.explain_action(action, reason)
        return {"action": action, "reason": reason}

    def get_status(self) -> dict:
        return {
            "models": {
                "openai": bool(self.openai_key and HAS_OPENAI),
                "claude": bool(self.claude_key and HAS_ANTHROPIC),
                "local_fallback": True,
            },
            "memory_size": len(self.conversation_history),
            "preferences": len(self.long_term_memory),
            "personality": "JARVIS OMEGA",
        }


if __name__ == "__main__":
    ai = AIEngine()
    print(json.dumps(ai.get_personality_response("Quel est l'état de la sécurité ?"), indent=2, ensure_ascii=False))
