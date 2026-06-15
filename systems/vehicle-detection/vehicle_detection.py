# Vehicle Detection System - J.A.R.V.I.S.

import json
import cv2
import numpy as np
from datetime import datetime
from dotenv import load_dotenv
import os

try:
    import pytesseract
except ImportError:
    print("Warning: pytesseract not installed")

load_dotenv()

class VehicleDetectionSystem:
    def __init__(self):
        self.detected_vehicles = {}
        self.trusted_vehicles = {}
        self.vehicle_alerts = []
        self.camera_feeds = {}
    
    def add_camera_feed(self, camera_id, camera_name, rtsp_url):
        """Add a camera feed for vehicle detection"""
        self.camera_feeds[camera_id] = {
            "id": camera_id,
            "name": camera_name,
            "rtsp_url": rtsp_url,
            "status": "active",
            "added_at": datetime.now().isoformat()
        }
        return self.camera_feeds[camera_id]
    
    def detect_license_plate(self, frame):
        """Detect and recognize license plate using OCR"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect edges
            edges = cv2.Canny(gray, 100, 200)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            
            license_plates = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # License plate aspect ratio filter
                if 2 < w/h < 5 and w > 50 and h > 20:
                    plate_region = frame[y:y+h, x:x+w]
                    
                    # OCR recognition
                    try:
                        plate_text = pytesseract.image_to_string(plate_region, config='--psm 8')
                        license_plates.append({
                            "text": plate_text.strip(),
                            "confidence": 0.85,
                            "bounding_box": {"x": x, "y": y, "w": w, "h": h}
                        })
                    except:
                        pass
            
            return license_plates
        
        except Exception as e:
            print(f"❌ License plate detection error: {e}")
            return []
    
    def process_camera_feed(self, camera_id):
        """Process video feed from camera"""
        if camera_id not in self.camera_feeds:
            return {"error": "Camera not found"}
        
        camera = self.camera_feeds[camera_id]
        
        try:
            # Open video stream
            cap = cv2.VideoCapture(camera['rtsp_url'])
            
            ret, frame = cap.read()
            if ret:
                # Detect license plates
                plates = self.detect_license_plate(frame)
                
                for plate in plates:
                    self.process_vehicle_detection(plate, camera_id)
            
            cap.release()
            return {"status": "processed", "plates_detected": len(plates)}
        
        except Exception as e:
            return {"error": str(e)}
    
    def process_vehicle_detection(self, plate_data, camera_id):
        """Process detected vehicle"""
        plate_number = plate_data['text']
        
        # Check if vehicle is trusted
        if plate_number in self.trusted_vehicles:
            vehicle = self.trusted_vehicles[plate_number]
            print(f"✅ Trusted vehicle detected: {vehicle['name']} ({plate_number})")
            
            # Trigger automatic actions
            self.trigger_vehicle_actions(vehicle, "unlock")
        else:
            print(f"🚨 Unknown vehicle detected: {plate_number}")
            self.create_vehicle_alert(plate_number, camera_id, "unknown_vehicle")
    
    def add_trusted_vehicle(self, plate_number, vehicle_name, vehicle_type="car", owner=""):
        """Add vehicle to trusted list"""
        self.trusted_vehicles[plate_number] = {
            "plate_number": plate_number,
            "name": vehicle_name,
            "type": vehicle_type,
            "owner": owner,
            "added_at": datetime.now().isoformat()
        }
        return self.trusted_vehicles[plate_number]
    
    def trigger_vehicle_actions(self, vehicle, action):
        """Trigger actions for detected vehicle"""
        actions = {
            "unlock": [
                "open_garage",
                "unlock_door",
                "turn_on_lights"
            ],
            "lock": [
                "close_garage",
                "lock_door",
                "turn_off_lights"
            ]
        }
        
        return {
            "vehicle": vehicle['name'],
            "action": action,
            "triggered_actions": actions.get(action, []),
            "timestamp": datetime.now().isoformat()
        }
    
    def create_vehicle_alert(self, plate_number, camera_id, alert_type):
        """Create vehicle detection alert"""
        alert = {
            "type": alert_type,
            "plate_number": plate_number,
            "camera_id": camera_id,
            "timestamp": datetime.now().isoformat(),
            "severity": "HIGH"
        }
        self.vehicle_alerts.append(alert)
        return alert
    
    def get_vehicle_status(self):
        """Get current vehicle detection status"""
        return {
            "cameras_active": len(self.camera_feeds),
            "vehicles_detected": len(self.detected_vehicles),
            "trusted_vehicles": len(self.trusted_vehicles),
            "recent_alerts": self.vehicle_alerts[-5:] if self.vehicle_alerts else []
        }

# Main execution
if __name__ == "__main__":
    system = VehicleDetectionSystem()
    system.add_camera_feed("front_camera", "Front Door Camera", "rtsp://camera.local/stream")
    system.add_trusted_vehicle("ABC-123-DE", "Voiture de John", "sedan", "john@example.com")
    print(json.dumps(system.get_vehicle_status(), indent=2))