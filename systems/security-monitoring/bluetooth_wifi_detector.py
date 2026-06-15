# Bluetooth & WiFi Detection System - J.A.R.V.I.S.

import asyncio
import json
from datetime import datetime
from dotenv import load_dotenv
import os

try:
    from bleak import BleakScanner
except ImportError:
    print("Warning: bleak not installed. Install with: pip install bleak")

try:
    import nmap
except ImportError:
    print("Warning: nmap not installed. Install with: pip install python-nmap")

load_dotenv()

class BluetoothWiFiDetector:
    def __init__(self):
        self.detected_bluetooth_devices = {}
        self.detected_wifi_devices = {}
        self.trusted_devices = {}
        self.alerts = []
        self.scan_interval = 30  # seconds
    
    async def scan_bluetooth(self):
        """Scan for Bluetooth devices"""
        try:
            scanner = BleakScanner()
            devices = await scanner.discover(timeout=10)
            
            current_devices = {}
            for device in devices:
                mac_address = device.address
                device_name = device.name or "Unknown"
                rssi = device.rssi or 0
                
                current_devices[mac_address] = {
                    "mac_address": mac_address,
                    "name": device_name,
                    "rssi": rssi,
                    "timestamp": datetime.now().isoformat(),
                    "type": "bluetooth"
                }
                
                # Check if device is trusted
                if mac_address not in self.trusted_devices:
                    self.create_alert(
                        alert_type="unknown_bluetooth",
                        mac_address=mac_address,
                        device_name=device_name,
                        rssi=rssi
                    )
                else:
                    print(f"✅ Trusted Bluetooth device: {device_name}")
            
            self.detected_bluetooth_devices = current_devices
            return current_devices
        
        except Exception as e:
            print(f"❌ Bluetooth scan error: {e}")
            return {}
    
    def scan_wifi(self):
        """Scan for WiFi devices on network"""
        try:
            nm = nmap.PortScanner()
            nm.scan(hosts='192.168.1.0/24', arguments='-sn -T4')
            
            current_devices = {}
            for host in nm.all_hosts():
                if nm[host].state() == 'up':
                    ip_address = host
                    hostname = nm[host].hostname() or "Unknown"
                    mac_address = nm[host]['osmatch'][0]['osclass'][0]['osfamily'] if nm[host]['osmatch'] else "Unknown"
                    
                    current_devices[ip_address] = {
                        "ip_address": ip_address,
                        "hostname": hostname,
                        "mac_address": mac_address,
                        "timestamp": datetime.now().isoformat(),
                        "type": "wifi"
                    }
                    
                    if ip_address not in self.trusted_devices:
                        self.create_alert(
                            alert_type="unknown_wifi",
                            ip_address=ip_address,
                            hostname=hostname
                        )
                    else:
                        print(f"✅ Trusted WiFi device: {hostname}")
            
            self.detected_wifi_devices = current_devices
            return current_devices
        
        except Exception as e:
            print(f"❌ WiFi scan error: {e}")
            return {}
    
    def add_trusted_device(self, mac_or_ip, device_name, device_type="bluetooth"):
        """Add device to trusted list"""
        self.trusted_devices[mac_or_ip] = {
            "identifier": mac_or_ip,
            "name": device_name,
            "type": device_type,
            "added_at": datetime.now().isoformat()
        }
        return self.trusted_devices[mac_or_ip]
    
    def remove_trusted_device(self, mac_or_ip):
        """Remove device from trusted list"""
        if mac_or_ip in self.trusted_devices:
            del self.trusted_devices[mac_or_ip]
            return {"status": "device_removed"}
        return {"error": "Device not found"}
    
    def create_alert(self, alert_type, **kwargs):
        """Create a security alert"""
        alert = {
            "type": alert_type,
            "timestamp": datetime.now().isoformat(),
            "severity": "HIGH",
            "data": kwargs
        }
        self.alerts.append(alert)
        print(f"🚨 ALERT: {alert_type} - {kwargs}")
        return alert
    
    def get_all_detected_devices(self):
        """Get all detected devices (Bluetooth + WiFi)"""
        return {
            "bluetooth_devices": list(self.detected_bluetooth_devices.values()),
            "wifi_devices": list(self.detected_wifi_devices.values()),
            "total_bluetooth": len(self.detected_bluetooth_devices),
            "total_wifi": len(self.detected_wifi_devices)
        }
    
    def get_alerts(self):
        """Get recent alerts"""
        return {
            "total_alerts": len(self.alerts),
            "recent_alerts": self.alerts[-10:] if self.alerts else []
        }
    
    async def continuous_scan(self):
        """Continuously scan for devices"""
        while True:
            print(f"\n🔍 Scanning for devices at {datetime.now().isoformat()}")
            await self.scan_bluetooth()
            self.scan_wifi()
            await asyncio.sleep(self.scan_interval)

# Main execution
if __name__ == "__main__":
    detector = BluetoothWiFiDetector()
    
    # Add some trusted devices
    detector.add_trusted_device("AA:BB:CC:DD:EE:FF", "iPhone de John", "bluetooth")
    detector.add_trusted_device("192.168.1.100", "Laptop de John", "wifi")
    
    # Run async scan
    asyncio.run(detector.scan_bluetooth())