// 📲 BLUELINK - Bluetooth & Device Detection System
import { EventEmitter } from 'events';

export interface BluetoothDevice {
  id: string;
  name: string;
  macAddress: string;
  signalStrength: number; // dBm (-100 to 0)
  type: 'phone' | 'watch' | 'headphones' | 'car' | 'accessory';
  lastSeen: Date;
  owner: string;
}

export interface GeoZone {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  radius: number; // meters
  automations: string[];
}

export interface UserLocation {
  userId: string;
  name: string;
  latitude: number;
  longitude: number;
  currentZone?: string;
  lastUpdate: Date;
}

export class BLUELINK extends EventEmitter {
  private bluetoothDevices: Map<string, BluetoothDevice> = new Map();
  private geoZones: Map<string, GeoZone> = new Map();
  private userLocations: Map<string, UserLocation> = new Map();

  constructor() {
    super();
    console.log('📲 [BLUELINK] Bluetooth & Geolocation System Initialized');
  }

  // Detect Bluetooth device
  async detectBluetoothDevice(device: BluetoothDevice): Promise<void> {
    this.bluetoothDevices.set(device.macAddress, device);
    console.log(`📱 [BLUELINK] Detected: ${device.name} (Signal: ${device.signalStrength}dBm)`);
    this.emit('bluetooth:deviceDetected', device);
  }

  // Register geolocation zone
  registerGeoZone(zone: GeoZone): void {
    this.geoZones.set(zone.id, zone);
    console.log(`📍 [BLUELINK] Zone registered: ${zone.name}`);
    this.emit('geo:zoneRegistered', zone);
  }

  // Update user location
  async updateUserLocation(location: UserLocation): Promise<void> {
    this.userLocations.set(location.userId, location);
    
    // Check if user entered a zone
    for (const zone of this.geoZones.values()) {
      const distance = this.calculateDistance(
        location.latitude,
        location.longitude,
        zone.latitude,
        zone.longitude
      );

      if (distance <= zone.radius) {
        if (location.currentZone !== zone.id) {
          console.log(`🎯 [BLUELINK] ${location.name} entered ${zone.name}`);
          this.emit('geo:zoneEntered', { user: location, zone });
          location.currentZone = zone.id;
        }
      } else if (location.currentZone === zone.id) {
        console.log(`👋 [BLUELINK] ${location.name} left ${zone.name}`);
        this.emit('geo:zoneLeft', { user: location, zone });
        location.currentZone = undefined;
      }
    }

    this.userLocations.set(location.userId, location);
  }

  // Device arrival automation
  async onDeviceArrival(deviceMac: string): Promise<void> {
    const device = this.bluetoothDevices.get(deviceMac);
    if (!device) return;

    console.log(`🏠 [BLUELINK] ${device.name} arrived home`);
    console.log('  → Opening gate');
    console.log('  → Turning on lights');
    console.log('  → Setting welcome message');
    this.emit('arrival:automation', device);
  }

  // Device departure automation
  async onDeviceDeparture(deviceMac: string): Promise<void> {
    const device = this.bluetoothDevices.get(deviceMac);
    if (!device) return;

    console.log(`👋 [BLUELINK] ${device.name} left home`);
    console.log('  → Activating alarm');
    console.log('  → Turning off lights');
    console.log('  → Switching to away mode');
    this.emit('departure:automation', device);
  }

  // Calculate distance between two coordinates (Haversine formula)
  private calculateDistance(lat1: number, lon1: number, lat2: number, lon2: number): number {
    const R = 6371000; // Earth radius in meters
    const rad1 = (lat1 * Math.PI) / 180;
    const rad2 = (lat2 * Math.PI) / 180;
    const deltaLat = ((lat2 - lat1) * Math.PI) / 180;
    const deltaLon = ((lon2 - lon1) * Math.PI) / 180;

    const a = Math.sin(deltaLat / 2) * Math.sin(deltaLat / 2) +
              Math.cos(rad1) * Math.cos(rad2) * Math.sin(deltaLon / 2) * Math.sin(deltaLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));

    return R * c;
  }

  // Get all Bluetooth devices
  getAllBluetoothDevices(): BluetoothDevice[] {
    return Array.from(this.bluetoothDevices.values());
  }

  // Get user locations
  getUserLocations(): UserLocation[] {
    return Array.from(this.userLocations.values());
  }

  // Get nearby devices
  getNearbyDevices(threshold: number = -70): BluetoothDevice[] {
    return Array.from(this.bluetoothDevices.values()).filter(
      d => d.signalStrength >= threshold
    );
  }
}

export default BLUELINK;