# Emergency Shutdown System - J.A.R.V.I.S.

import json
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

class EmergencyShutdownSystem:
    def __init__(self):
        self.shutdown_active = False
        self.shutdown_history = []
        self.emergency_contacts = []
        self.authorized_voices = []
    
    def add_emergency_contact(self, contact_name, email, phone):
        """Add emergency contact"""
        self.emergency_contacts.append({
            "name": contact_name,
            "email": email,
            "phone": phone
        })
        return {"status": "contact_added", "name": contact_name}
    
    def add_authorized_voice(self, voice_id, user_name):
        """Register authorized voice for emergency commands"""
        self.authorized_voices.append({
            "voice_id": voice_id,
            "user_name": user_name,
            "registered_at": datetime.now().isoformat()
        })
        return {"status": "voice_registered", "user": user_name}
    
    def trigger_emergency_shutdown(self, trigger_type, triggered_by, reason=""):
        """Trigger emergency shutdown"""
        shutdown_event = {
            "timestamp": datetime.now().isoformat(),
            "trigger_type": trigger_type,  # "voice_command", "button", "security_alert", etc.
            "triggered_by": triggered_by,
            "reason": reason,
            "actions": [
                "disable_alarm",
                "lock_all_doors",
                "disconnect_devices",
                "disable_automation",
                "send_notifications",
                "log_event"
            ]
        }
        
        self.shutdown_active = True
        self.shutdown_history.append(shutdown_event)
        
        # Execute shutdown actions
        self.execute_shutdown_actions(shutdown_event)
        
        return shutdown_event
    
    def execute_shutdown_actions(self, shutdown_event):
        """Execute all shutdown actions"""
        print("\n" + "="*50)
        print("🆘 EMERGENCY SHUTDOWN INITIATED")
        print("="*50)
        
        # 1. Disable alarm
        print("1. ⏹️ Disabling alarm system...")
        self.disable_alarm()
        
        # 2. Lock all doors
        print("2. 🔒 Locking all doors...")
        self.lock_all_doors()
        
        # 3. Disconnect devices
        print("3. 🔌 Disconnecting all devices...")
        self.disconnect_all_devices()
        
        # 4. Disable automation
        print("4. ⚙️ Disabling automations...")
        self.disable_automations()
        
        # 5. Send notifications
        print("5. 📬 Sending emergency notifications...")
        self.send_emergency_notifications(shutdown_event)
        
        # 6. Log event
        print("6. 📝 Logging shutdown event...")
        self.log_shutdown_event(shutdown_event)
        
        print("\n✅ Emergency shutdown completed!")
        print("="*50 + "\n")
    
    def disable_alarm(self):
        """Disable alarm system"""
        return {"status": "alarm_disabled", "timestamp": datetime.now().isoformat()}
    
    def lock_all_doors(self):
        """Lock all doors"""
        return {
            "status": "doors_locked",
            "doors_locked": ["front_door", "back_door", "garage_door"],
            "timestamp": datetime.now().isoformat()
        }
    
    def disconnect_all_devices(self):
        """Disconnect all smart home devices"""
        return {
            "status": "devices_disconnected",
            "devices": ["lights", "thermostat", "tv", "speakers"],
            "timestamp": datetime.now().isoformat()
        }
    
    def disable_automations(self):
        """Disable all automations"""
        return {
            "status": "automations_disabled",
            "timestamp": datetime.now().isoformat()
        }
    
    def send_emergency_notifications(self, shutdown_event):
        """Send notifications to emergency contacts"""
        notifications = []
        
        for contact in self.emergency_contacts:
            notification = {
                "type": "emergency_shutdown",
                "recipient": contact['name'],
                "email": contact['email'],
                "phone": contact['phone'],
                "message": f"Emergency shutdown triggered at {shutdown_event['timestamp']}: {shutdown_event['reason']}",
                "timestamp": datetime.now().isoformat()
            }
            notifications.append(notification)
            print(f"   📧 Email sent to {contact['email']}")
            print(f"   📱 SMS sent to {contact['phone']}")
        
        return {"notifications_sent": len(notifications)}
    
    def log_shutdown_event(self, shutdown_event):
        """Log shutdown event"""
        return {
            "status": "event_logged",
            "event": shutdown_event,
            "timestamp": datetime.now().isoformat()
        }
    
    def restore_system(self, authorized_code):
        """Restore system after emergency shutdown"""
        if authorized_code == os.getenv('ADMIN_CODE', '0000'):
            self.shutdown_active = False
            return {
                "status": "system_restored",
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {"error": "Unauthorized code"}
    
    def get_shutdown_status(self):
        """Get current shutdown status"""
        return {
            "shutdown_active": self.shutdown_active,
            "emergency_contacts": len(self.emergency_contacts),
            "authorized_voices": len(self.authorized_voices),
            "total_shutdowns": len(self.shutdown_history),
            "last_shutdown": self.shutdown_history[-1] if self.shutdown_history else None
        }

# Main execution
if __name__ == "__main__":
    system = EmergencyShutdownSystem()
    system.add_emergency_contact("John", "john@example.com", "+33612345678")
    system.add_authorized_voice("voice_001", "John")
    
    # Simulate voice command
    shutdown = system.trigger_emergency_shutdown(
        trigger_type="voice_command",
        triggered_by="John",
        reason="Jarvis, Désactivation"
    )
    
    print(json.dumps(system.get_shutdown_status(), indent=2))