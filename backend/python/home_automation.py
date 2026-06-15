# Home Automation Service - J.A.R.V.I.S.

import os
import json
from datetime import datetime
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

class HomeAutomation:
    def __init__(self):
        self.mqtt_broker = os.getenv('MQTT_BROKER', 'mqtt://localhost:1883')
        self.devices = {}
        self.automations = {}
        self.schedules = {}
        
        # MQTT Client
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
    
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("✅ Connected to Home Automation MQTT")
            client.subscribe("home/devices/#")
    
    def on_message(self, client, userdata, msg):
        print(f"📡 Device Update: {msg.topic} = {msg.payload.decode()}")
        self.update_device_status(msg.topic, msg.payload.decode())
    
    def add_device(self, device_id, device_name, device_type, mqtt_topic):
        """Add a new smart home device"""
        self.devices[device_id] = {
            "id": device_id,
            "name": device_name,
            "type": device_type,
            "mqtt_topic": mqtt_topic,
            "status": "unknown",
            "added_at": datetime.now().isoformat()
        }
        return self.devices[device_id]
    
    def control_device(self, device_id, action, params=None):
        """Control a smart home device"""
        if device_id not in self.devices:
            return {"error": f"Device {device_id} not found"}
        
        device = self.devices[device_id]
        mqtt_topic = device['mqtt_topic']
        
        payload = {
            "action": action,
            "params": params or {},
            "timestamp": datetime.now().isoformat()
        }
        
        self.client.publish(mqtt_topic, json.dumps(payload))
        
        return {
            "status": "command_sent",
            "device_id": device_id,
            "action": action,
            "timestamp": datetime.now().isoformat()
        }
    
    def update_device_status(self, topic, payload_str):
        """Update device status from MQTT message"""
        try:
            payload = json.loads(payload_str)
            for device_id, device in self.devices.items():
                if device['mqtt_topic'] == topic:
                    device['status'] = payload.get('status', 'unknown')
                    device['last_update'] = datetime.now().isoformat()
        except Exception as e:
            print(f"Error updating device status: {e}")
    
    def create_automation(self, automation_id, name, trigger, action):
        """Create an automation rule"""
        self.automations[automation_id] = {
            "id": automation_id,
            "name": name,
            "trigger": trigger,
            "action": action,
            "enabled": True,
            "created_at": datetime.now().isoformat()
        }
        return self.automations[automation_id]
    
    def create_schedule(self, schedule_id, device_id, action, time, days):
        """Create a scheduled action"""
        self.schedules[schedule_id] = {
            "id": schedule_id,
            "device_id": device_id,
            "action": action,
            "time": time,
            "days": days,
            "enabled": True,
            "created_at": datetime.now().isoformat()
        }
        return self.schedules[schedule_id]
    
    def get_all_devices(self):
        """Get list of all devices"""
        return list(self.devices.values())
    
    def connect_to_broker(self):
        """Connect to MQTT broker"""
        broker_url = self.mqtt_broker.replace('mqtt://', '')
        self.client.connect(broker_url, 1883, 60)
        self.client.loop_start()

# Initialize Home Automation
if __name__ == "__main__":
    ha = HomeAutomation()
    ha.add_device("light_1", "Salon Light", "light", "home/devices/lights/salon")
    ha.add_device("thermostat_1", "Thermostat", "thermostat", "home/devices/thermostat/main")
    print(json.dumps(ha.get_all_devices(), indent=2))