# TTS Service - J.A.R.V.I.S.

import os
import json
from dotenv import load_dotenv
from elevenlabs import generate, stream, voices

load_dotenv()

class TTSService:
    def __init__(self):
        self.elevenlabs_key = os.getenv('ELEVENLABS_API_KEY')
        self.default_voice = "Rachel"
        self.personality_tones = {
            "normal": "Rachel",
            "alert": "Adam",
            "emergency": "Bella",
            "calm": "Aria"
        }
    
    def synthesize_speech(self, text, tone="normal"):
        """Synthesize speech from text"""
        try:
            voice_name = self.personality_tones.get(tone, self.default_voice)
            
            # Generate audio using ElevenLabs
            audio = generate(
                text=text,
                voice=voice_name,
                api_key=self.elevenlabs_key
            )
            
            return {
                "status": "success",
                "text": text,
                "tone": tone,
                "voice": voice_name,
                "audio_data": audio
            }
        except Exception as e:
            return {"error": str(e)}
    
    def speak(self, text, tone="normal"):
        """Play speech immediately"""
        try:
            voice_name = self.personality_tones.get(tone, self.default_voice)
            
            audio = generate(
                text=text,
                voice=voice_name,
                api_key=self.elevenlabs_key
            )
            
            stream(audio)
            
            return {"status": "speaking", "text": text}
        except Exception as e:
            return {"error": str(e)}
    
    def alarm_announcement(self):
        """Play alarm announcement"""
        announcement = "Attention! Security alarm activated. All doors are locked. Cameras are recording."
        return self.speak(announcement, tone="alert")
    
    def emergency_shutdown_announcement(self):
        """Play emergency shutdown announcement"""
        announcement = "Emergency shutdown activated. System is secured."
        return self.speak(announcement, tone="emergency")
    
    def welcome_message(self, username):
        """Play welcome message"""
        message = f"Welcome home, {username}. I am J.A.R.V.I.S., your intelligent home assistant. All systems are functioning normally."
        return self.speak(message, tone="calm")

# Initialize TTS Service
if __name__ == "__main__":
    tts = TTSService()
    response = tts.synthesize_speech("Hello, I am J.A.R.V.I.S.")
    print(json.dumps({"status": response.get("status"), "voice": response.get("voice")}, indent=2))