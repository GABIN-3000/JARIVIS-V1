// 🏠 JARVIS - Core Home Automation System
import { EventEmitter } from 'events';

export interface Device {
  id: string;
  name: string;
  type: 'light' | 'door' | 'window' | 'camera' | 'sensor' | 'heating' | 'cooling' | 'blinds';
  status: 'on' | 'off' | 'active' | 'inactive';
  location: string;
  ipAddress: string;
  macAddress: string;
  lastActivity: Date;
  confidenceLevel: number;
}

export interface Room {
  id: string;
  name: string;
  devices: Device[];
  temperature: number;
  humidity: number;
  luminosity: number;
  presence: boolean;
  occupancy: number;
}

export interface HomeState {
  mode: 'NORMAL' | 'NIGHT' | 'CINEMA' | 'VACATION' | 'WORK' | 'EMERGENCY';
  alertLevel: 'NORMAL' | 'ATTENTION' | 'SURVEILLANCE' | 'INTRUSION' | 'CRITICAL';
  timestamp: Date;
}

export class CoreHomeAutomation extends EventEmitter {
  private rooms: Map<string, Room> = new Map();
  private devices: Map<string, Device> = new Map();
  private homeState: HomeState = {
    mode: 'NORMAL',
    alertLevel: 'NORMAL',
    timestamp: new Date(),
  };

  constructor() {
    super();
    this.initialize();
  }

  private initialize(): void {
    console.log('🏠 [JARVIS] Initializing Home Automation System...');
  }

  // Register device
  registerDevice(device: Device): void {
    this.devices.set(device.id, device);
    console.log(`✅ [JARVIS] Device registered: ${device.name} (${device.type})`);
    this.emit('device:registered', device);
  }

  // Register room
  registerRoom(room: Room): void {
    this.rooms.set(room.id, room);
    console.log(`✅ [JARVIS] Room registered: ${room.name}`);
    this.emit('room:registered', room);
  }

  // Control device
  async controlDevice(deviceId: string, action: string, payload?: any): Promise<void> {
    const device = this.devices.get(deviceId);
    if (!device) {
      throw new Error(`Device not found: ${deviceId}`);
    }

    console.log(`🎛️ [JARVIS] Controlling ${device.name}: ${action}`);
    device.lastActivity = new Date();
    this.emit('device:controlled', { device, action, payload });
  }

  // Get all devices
  getAllDevices(): Device[] {
    return Array.from(this.devices.values());
  }

  // Get room by ID
  getRoom(roomId: string): Room | undefined {
    return this.rooms.get(roomId);
  }

  // Change home mode
  async setHomeMode(mode: HomeState['mode']): Promise<void> {
    this.homeState.mode = mode;
    this.homeState.timestamp = new Date();
    console.log(`🏠 [JARVIS] Home mode changed to: ${mode}`);
    this.emit('home:modeChanged', this.homeState);
  }

  // Set alert level
  async setAlertLevel(level: HomeState['alertLevel']): Promise<void> {
    this.homeState.alertLevel = level;
    this.homeState.timestamp = new Date();
    const colors: Record<string, string> = {
      'NORMAL': '🟢',
      'ATTENTION': '🟡',
      'SURVEILLANCE': '🟠',
      'INTRUSION': '🔴',
      'CRITICAL': '⚫',
    };
    console.log(`${colors[level]} [JARVIS] Alert level: ${level}`);
    this.emit('home:alertChanged', this.homeState);
  }

  // Get home state
  getHomeState(): HomeState {
    return { ...this.homeState };
  }
}

export default CoreHomeAutomation;