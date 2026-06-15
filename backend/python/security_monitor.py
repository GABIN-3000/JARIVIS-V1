# Security Monitoring System - J.A.R.V.I.S.

import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

class SecurityMonitor:
    def __init__(self):
        self.mqtt_broker = os.getenv('MQTT_BROKER', 'mqtt://localhost:1883')
        self.alarm_active = False
        self.trusted_devices = {}
        self.detected_devices = {}
        self.threats = []
        
        # MQTT Client
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
    
    def on_connect(self, client, userdata, flags, rc):
        """MQTT connection callback"""
        if rc == 0:
            print("✅ Connected to MQTT Broker")
            client.subscribe("home/security/#")
        else:
            print(f"❌ MQTT Connection failed with code {rc}")
    
    def on_message(self, client, userdata, msg):
        """MQTT message callback"""
        print(f"📡 MQTT: {msg.topic} = {msg.payload.decode()}")
        
        if "bluetooth" in msg.topic:
            self.process_bluetooth_detection(msg.payload.decode())
        elif "wifi" in msg.topic:
            self.process_wifi_detection(msg.payload.decode())
        elif "vehicle" in msg.topic:
            self.process_vehicle_detection(msg.payload.decode())
    
    def activate_alarm(self, code):
        """Activate security alarm"""
        if code == os.getenv('ADMIN_CODE', '0000'):
            self.alarm_active = True
            self.publish_to_mqtt("home/security/alarm", json.dumps({
                "status": "ACTIVATED",
                "timestamp": datetime.now().isoformat(),
                "actions": [
                    "doors_locked",
                    "cameras_recording",
                    "alarm_armed",
                    "tts_alert"
                ]
            }))
            return {"status": "alarm_activated", "timestamp": datetime.now().isoformat()}
        else:
            return {"error": "Invalid code"}
    
    def deactivate_alarm(self, code):
        """Deactivate security alarm"""
        if code == os.getenv('ADMIN_CODE', '0000'):
            self.alarm_active = False
            self.publish_to_mqtt("home/security/alarm", json.dumps({
                "status": "DEACTIVATED",
                "timestamp": datetime.now().isoformat()
            }))
            return {"status": "alarm_deactivated", "timestamp": datetime.now().isoformat()}
        else:
            return {"error": "Invalid code"}
    
    def process_bluetooth_detection(self, payload):
        """Process Bluetooth device detection"""
        data = json.loads(payload)
        mac_address = data.get('mac_address')
        device_name = data.get('device_name', 'Unknown')
        
        if mac_address not in self.trusted_devices:
            self.threats.append({
                "type": "unknown_bluetooth_device",
                "mac": mac_address,
                "name": device_name,
                "timestamp": datetime.now().isoformat(),
                "severity": "HIGH" if self.alarm_active else "MEDIUM"
            })
            print(f"🚨 Unknown Bluetooth device detected: {device_name} ({mac_address})")
    
    def process_wifi_detection(self, payload):
        """Process WiFi device detection"""
        data = json.loads(payload)
        device_ip = data.get('ip_address')
        device_name = data.get('device_name', 'Unknown')
        
        print(f"📡 WiFi device detected: {device_name} ({device_ip})")
    
    def process_vehicle_detection(self, payload):
        """Process vehicle detection"""
        data = json.loads(payload)
        plate_number = data.get('plate_number')
        vehicle_name = data.get('vehicle_name', 'Unknown')
        
        print(f"🚗 Vehicle detected: {vehicle_name} ({plate_number})")
    
    def publish_to_mqtt(self, topic, payload):
        """Publish message to MQTT"""
        self.client.publish(topic, payload)
    
    def connect_to_broker(self):
        """Connect to MQTT broker"""
        broker_url = self.mqtt_broker.replace('mqtt://', '')
        self.client.connect(broker_url, 1883, 60)
        self.client.loop_start()
    
    def get_status(self):
        """Get current security status"""
        return {
            "alarm_active": self.alarm_active,
            "devices_detected": len(self.detected_devices),
            "threats": len(self.threats),
            "last_scan": datetime.now().isoformat(),
            "recent_threats": self.threats[-5:] if self.threats else []
        }

# Initialize Security Monitor
if __name__ == "__main__":
    monitor = SecurityMonitor()
    monitor.connect_to_broker()
    print(json.dumps(monitor.get_status(), indent=2))