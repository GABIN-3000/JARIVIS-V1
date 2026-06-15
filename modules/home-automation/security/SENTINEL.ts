// 🛡️ SENTINEL - Advanced Security System
import { EventEmitter } from 'events';

export interface SecurityEvent {
  id: string;
  type: 'door_open' | 'window_open' | 'glass_break' | 'smoke' | 'fire' | 'water_leak' | 'gas_leak' | 'panic';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  location: string;
  timestamp: Date;
  resolved: boolean;
}

export interface SecurityScore {
  overall: number;
  doors: number;
  windows: number;
  cameras: number;
  sensors: number;
  network: number;
}

export class SENTINEL extends EventEmitter {
  private events: SecurityEvent[] = [];
  private securityScore: SecurityScore = {
    overall: 100,
    doors: 100,
    windows: 100,
    cameras: 100,
    sensors: 100,
    network: 100,
  };

  constructor() {
    super();
    console.log('🛡️ [SENTINEL] Security System Initialized');
  }

  // Report security event
  async reportSecurityEvent(event: Omit<SecurityEvent, 'id' | 'timestamp' | 'resolved'>): Promise<void> {
    const securityEvent: SecurityEvent = {
      ...event,
      id: `SEC-${Date.now()}`,
      timestamp: new Date(),
      resolved: false,
    };

    this.events.push(securityEvent);
    const severityEmoji: Record<string, string> = {
      'LOW': '🟢',
      'MEDIUM': '🟡',
      'HIGH': '🔴',
      'CRITICAL': '⚫',
    };

    console.log(`${severityEmoji[event.severity]} [SENTINEL] ${event.type} detected at ${event.location}`);
    this.updateSecurityScore();
    this.emit('security:eventDetected', securityEvent);
  }

  // Door/Window detection
  async detectDoorOpen(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'door_open',
      severity: 'MEDIUM',
      location,
    });
  }

  async detectWindowOpen(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'window_open',
      severity: 'MEDIUM',
      location,
    });
  }

  async detectGlassBreak(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'glass_break',
      severity: 'HIGH',
      location,
    });
  }

  // Fire & Smoke detection
  async detectSmoke(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'smoke',
      severity: 'HIGH',
      location,
    });
  }

  async detectFire(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'fire',
      severity: 'CRITICAL',
      location,
    });
  }

  // Water & Gas detection
  async detectWaterLeak(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'water_leak',
      severity: 'HIGH',
      location,
    });
  }

  async detectGasLeak(location: string): Promise<void> {
    await this.reportSecurityEvent({
      type: 'gas_leak',
      severity: 'CRITICAL',
      location,
    });
  }

  // Panic button
  async panicButton(): Promise<void> {
    await this.reportSecurityEvent({
      type: 'panic',
      severity: 'CRITICAL',
      location: 'HOME',
    });
  }

  // Update security score
  private updateSecurityScore(): void {
    const criticalEvents = this.events.filter(e => e.severity === 'CRITICAL').length;
    this.securityScore.overall = Math.max(0, 100 - criticalEvents * 10);
    this.emit('security:scoreUpdated', this.securityScore);
  }

  // Get security status
  getSecurityStatus(): { score: SecurityScore; events: SecurityEvent[] } {
    return {
      score: { ...this.securityScore },
      events: [...this.events],
    };
  }
}

export default SENTINEL;