// 🌐 NETWATCH - Advanced Network Monitoring System
import { EventEmitter } from 'events';

export interface NetworkDevice {
  id: string;
  name: string;
  manufacturer: string;
  ipAddress: string;
  macAddress: string;
  connectionType: 'Wi-Fi' | 'Ethernet' | 'Cellular';
  signalStrength: number;
  lastActivity: Date;
  confidenceLevel: number; // 0-100
  flagged: boolean;
}

export interface InternetMetrics {
  downloadSpeed: number; // Mbps
  uploadSpeed: number; // Mbps
  ping: number; // ms
  packetLoss: number; // %
  latency: number; // ms
  timestamp: Date;
}

export interface NetworkThreat {
  id: string;
  type: 'unknown_device' | 'port_scan' | 'brute_force' | 'abnormal_activity' | 'intrusion';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  sourceIp: string;
  timestamp: Date;
  resolved: boolean;
}

export class NETWATCH extends EventEmitter {
  private devices: Map<string, NetworkDevice> = new Map();
  private threats: NetworkThreat[] = [];
  private metrics: InternetMetrics[] = [];
  private firewallEnabled: boolean = true;
  private vpnEnabled: boolean = false;

  constructor() {
    super();
    console.log('🌐 [NETWATCH] Network Monitoring System Initialized');
  }

  // Register network device
  registerDevice(device: NetworkDevice): void {
    this.devices.set(device.ipAddress, device);
    console.log(`✅ [NETWATCH] Device registered: ${device.name} (${device.ipAddress})`);
    this.emit('network:deviceRegistered', device);
  }

  // Detect unknown device
  async detectUnknownDevice(ipAddress: string, macAddress: string): Promise<void> {
    const threat: NetworkThreat = {
      id: `THR-${Date.now()}`,
      type: 'unknown_device',
      severity: 'MEDIUM',
      sourceIp: ipAddress,
      timestamp: new Date(),
      resolved: false,
    };

    this.threats.push(threat);
    console.log(`⚠️ [NETWATCH] Unknown device detected: ${ipAddress} (${macAddress})`);
    this.emit('network:threatDetected', threat);
  }

  // Detect port scan
  async detectPortScan(sourceIp: string): Promise<void> {
    const threat: NetworkThreat = {
      id: `THR-${Date.now()}`,
      type: 'port_scan',
      severity: 'HIGH',
      sourceIp,
      timestamp: new Date(),
      resolved: false,
    };

    this.threats.push(threat);
    console.log(`🚨 [NETWATCH] Port scan detected from ${sourceIp}`);
    this.emit('network:threatDetected', threat);
  }

  // Detect brute force attempt
  async detectBruteForce(sourceIp: string, attempts: number): Promise<void> {
    const threat: NetworkThreat = {
      id: `THR-${Date.now()}`,
      type: 'brute_force',
      severity: 'CRITICAL',
      sourceIp,
      timestamp: new Date(),
      resolved: false,
    };

    this.threats.push(threat);
    console.log(`🔴 [NETWATCH] Brute force attack detected from ${sourceIp} (${attempts} attempts)`);
    this.emit('network:threatDetected', threat);
  }

  // Test internet speed
  async testInternetSpeed(): Promise<InternetMetrics> {
    // Simulated speed test
    const metrics: InternetMetrics = {
      downloadSpeed: 100 + Math.random() * 50,
      uploadSpeed: 50 + Math.random() * 30,
      ping: 20 + Math.random() * 10,
      packetLoss: Math.random() * 1,
      latency: 15 + Math.random() * 10,
      timestamp: new Date(),
    };

    this.metrics.push(metrics);
    console.log(`📊 [NETWATCH] Speed test: ↓${metrics.downloadSpeed.toFixed(2)}Mbps ↑${metrics.uploadSpeed.toFixed(2)}Mbps`);
    this.emit('network:speedTestComplete', metrics);
    return metrics;
  }

  // Get all connected devices
  getAllDevices(): NetworkDevice[] {
    return Array.from(this.devices.values());
  }

  // Get network map
  getNetworkMap(): { devices: NetworkDevice[]; threatLevel: string } {
    const criticalThreats = this.threats.filter(t => !t.resolved && t.severity === 'CRITICAL').length;
    const threatLevel = criticalThreats > 0 ? 'CRITICAL' : 'NORMAL';

    return {
      devices: this.getAllDevices(),
      threatLevel,
    };
  }

  // Toggle firewall
  toggleFirewall(enabled: boolean): void {
    this.firewallEnabled = enabled;
    console.log(`🔥 [NETWATCH] Firewall ${enabled ? 'ENABLED' : 'DISABLED'}`);
    this.emit('network:firewallToggled', enabled);
  }

  // Toggle VPN
  toggleVPN(enabled: boolean): void {
    this.vpnEnabled = enabled;
    console.log(`🔐 [NETWATCH] VPN ${enabled ? 'CONNECTED' : 'DISCONNECTED'}`);
    this.emit('network:vpnToggled', enabled);
  }

  // Get network status
  getNetworkStatus() {
    return {
      devices: this.getAllDevices(),
      threats: this.threats.filter(t => !t.resolved),
      firewallEnabled: this.firewallEnabled,
      vpnEnabled: this.vpnEnabled,
      lastMetrics: this.metrics[this.metrics.length - 1],
    };
  }
}

export default NETWATCH;