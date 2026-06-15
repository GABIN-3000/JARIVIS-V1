# Network Antivirus System - J.A.R.V.I.S.

import json
from datetime import datetime
from dotenv import load_dotenv
import os
from collections import defaultdict

load_dotenv()

class NetworkAntivirus:
    def __init__(self):
        self.threats = []
        self.blocked_ips = []
        self.monitored_traffic = defaultdict(list)
        self.malware_signatures = self.load_malware_signatures()
        self.threat_level = "LOW"
    
    def load_malware_signatures(self):
        """Load known malware signatures"""
        return {
            "port_scanning": ["nmap", "zmap", "masscan"],
            "brute_force": ["multiple_failed_attempts", "ssh_brute_force"],
            "sql_injection": ["union select", "' or 1=1", "drop table"],
            "xss_attack": ["<script>", "javascript:", "onerror="],
            "ddos_patterns": ["syn_flood", "udp_flood", "http_flood"],
            "botnet_c2": ["known_c2_domain", "known_c2_ip"]
        }
    
    def analyze_traffic(self, source_ip, destination_ip, port, payload):
        """Analyze network traffic for threats"""
        threat_score = 0
        detected_threats = []
        
        # Check for port scanning patterns
        if self.is_port_scan(source_ip, port):
            threat_score += 30
            detected_threats.append("port_scanning")
        
        # Check for brute force patterns
        if self.is_brute_force(source_ip):
            threat_score += 40
            detected_threats.append("brute_force_attempt")
        
        # Check payload for malicious content
        if self.contains_malicious_payload(payload):
            threat_score += 50
            detected_threats.append("malicious_payload")
        
        # Check for known C&C communications
        if self.is_known_c2_communication(destination_ip):
            threat_score += 60
            detected_threats.append("botnet_c2_communication")
        
        self.monitored_traffic[source_ip].append({
            "timestamp": datetime.now().isoformat(),
            "destination": destination_ip,
            "port": port,
            "threat_score": threat_score,
            "threats": detected_threats
        })
        
        if threat_score > 0:
            self.create_threat_alert(source_ip, threat_score, detected_threats)
        
        return {
            "threat_score": threat_score,
            "threats_detected": detected_threats,
            "action_taken": "monitor" if threat_score < 50 else "block"
        }
    
    def is_port_scan(self, source_ip, port):
        """Detect port scanning behavior"""
        if source_ip not in self.monitored_traffic:
            return False
        
        recent_ports = []
        for traffic in self.monitored_traffic[source_ip][-100:]:
            recent_ports.append(traffic['port'])
        
        # If more than 10 different ports in last 100 packets = suspicious
        unique_ports = len(set(recent_ports))
        return unique_ports > 10
    
    def is_brute_force(self, source_ip):
        """Detect brute force attempts"""
        if source_ip not in self.monitored_traffic:
            return False
        
        # Count failed attempts
        failed_attempts = len(self.monitored_traffic[source_ip][-50:])
        return failed_attempts > 20
    
    def contains_malicious_payload(self, payload):
        """Check if payload contains malicious content"""
        if not payload:
            return False
        
        malicious_strings = [
            "union select",
            "drop table",
            "<script>",
            "javascript:",
            "eval(",
            "exec(",
            "system("
        ]
        
        payload_lower = payload.lower()
        return any(pattern in payload_lower for pattern in malicious_strings)
    
    def is_known_c2_communication(self, destination_ip):
        """Check if destination IP is known C&C server"""
        known_c2_servers = [
            "10.0.0.1",  # Example
            "192.168.1.1"
        ]
        return destination_ip in known_c2_servers
    
    def create_threat_alert(self, source_ip, threat_score, threats):
        """Create a threat alert"""
        alert = {
            "timestamp": datetime.now().isoformat(),
            "source_ip": source_ip,
            "threat_score": threat_score,
            "threats": threats,
            "severity": "CRITICAL" if threat_score > 80 else "HIGH" if threat_score > 50 else "MEDIUM",
            "action": "blocked" if threat_score > 80 else "monitored"
        }
        
        self.threats.append(alert)
        
        # Block IP if threat score is critical
        if threat_score > 80:
            self.block_ip(source_ip)
        
        print(f"🚨 THREAT ALERT: {alert}")
        return alert
    
    def block_ip(self, ip_address):
        """Block an IP address"""
        if ip_address not in self.blocked_ips:
            self.blocked_ips.append(ip_address)
            print(f"🔒 Blocked IP: {ip_address}")
        return {"status": "ip_blocked", "ip": ip_address}
    
    def get_antivirus_status(self):
        """Get current antivirus status"""
        critical_threats = len([t for t in self.threats if t['severity'] == 'CRITICAL'])
        high_threats = len([t for t in self.threats if t['severity'] == 'HIGH'])
        
        if critical_threats > 0:
            threat_level = "CRITICAL"
        elif high_threats > 5:
            threat_level = "HIGH"
        else:
            threat_level = "LOW"
        
        return {
            "threat_level": threat_level,
            "total_threats": len(self.threats),
            "critical_threats": critical_threats,
            "high_threats": high_threats,
            "blocked_ips": len(self.blocked_ips),
            "monitored_ips": len(self.monitored_traffic),
            "recent_threats": self.threats[-10:] if self.threats else []
        }

# Main execution
if __name__ == "__main__":
    antivirus = NetworkAntivirus()
    result = antivirus.analyze_traffic("192.168.1.100", "8.8.8.8", 443, "")
    print(json.dumps(antivirus.get_antivirus_status(), indent=2))