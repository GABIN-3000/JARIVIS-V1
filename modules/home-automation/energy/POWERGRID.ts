// ⚡ POWERGRID - Advanced Energy Management System
import { EventEmitter } from 'events';

export interface EnergyDevice {
  id: string;
  name: string;
  location: string;
  powerConsumption: number; // Watts
  isActive: boolean;
  lastActivity: Date;
  monthlyConsumption: number; // kWh
}

export interface RoomEnergyStats {
  roomName: string;
  currentConsumption: number; // Watts
  deviceCount: number;
  activesDevices: number;
  costPerHour: number; // €
}

export interface EnergyPrediction {
  timestamp: Date;
  predictedConsumption: number; // kWh
  predictedCost: number; // €
  trend: 'UP' | 'DOWN' | 'STABLE';
}

export class POWERGRID extends EventEmitter {
  private devices: Map<string, EnergyDevice> = new Map();
  private electricityRatePerKwh: number = 0.15; // €/kWh
  private predictions: EnergyPrediction[] = [];

  constructor() {
    super();
    console.log('⚡ [POWERGRID] Energy Management System Initialized');
  }

  // Register energy device
  registerDevice(device: EnergyDevice): void {
    this.devices.set(device.id, device);
    console.log(`⚡ [POWERGRID] Device registered: ${device.name} (${device.powerConsumption}W)`);
    this.emit('energy:deviceRegistered', device);
  }

  // Get current power consumption
  getCurrentConsumption(): number {
    let total = 0;
    for (const device of this.devices.values()) {
      if (device.isActive) {
        total += device.powerConsumption;
      }
    }
    return total;
  }

  // Get current cost
  getCurrentCost(): number {
    const watts = this.getCurrentConsumption();
    const kwh = watts / 1000;
    const hoursPerMonth = 730;
    return (kwh * this.electricityRatePerKwh) / hoursPerMonth;
  }

  // Detect forgotten device
  async detectForgottenDevice(): Promise<void> {
    for (const device of this.devices.values()) {
      if (device.isActive) {
        const timeSinceActivity = Date.now() - device.lastActivity.getTime();
        const hoursInactive = timeSinceActivity / (1000 * 60 * 60);

        if (hoursInactive > 2 && device.name.includes('TV')) {
          console.log(`📺 [POWERGRID] ${device.name} left on for ${hoursInactive.toFixed(1)} hours`);
          this.emit('energy:forgottenDevice', device);
        }
      }
    }
  }

  // Get room energy stats
  getRoomEnergyStats(roomName: string): RoomEnergyStats {
    const roomDevices = Array.from(this.devices.values()).filter(d => d.location === roomName);
    const activeDevices = roomDevices.filter(d => d.isActive);
    const consumption = activeDevices.reduce((sum, d) => sum + d.powerConsumption, 0);

    return {
      roomName,
      currentConsumption: consumption,
      deviceCount: roomDevices.length,
      activesDevices: activeDevices.length,
      costPerHour: (consumption / 1000) * this.electricityRatePerKwh,
    };
  }

  // Predict monthly bill
  async predictMonthlyBill(): Promise<EnergyPrediction> {
    const avgConsumption = this.getCurrentConsumption() * 10; // Simplified
    const predictedCost = (avgConsumption / 1000) * this.electricityRatePerKwh * 730;
    
    const prediction: EnergyPrediction = {
      timestamp: new Date(),
      predictedConsumption: avgConsumption,
      predictedCost,
      trend: 'STABLE',
    };

    this.predictions.push(prediction);
    console.log(`💰 [POWERGRID] Predicted monthly bill: €${predictedCost.toFixed(2)}`);
    this.emit('energy:predictionUpdated', prediction);
    return prediction;
  }

  // Automatic optimization
  async optimizeConsumption(): Promise<void> {
    console.log('🔧 [POWERGRID] Starting automatic optimization...');
    
    // Turn off non-essential devices
    for (const device of this.devices.values()) {
      if (device.isActive && device.name.includes('Standby')) {
        console.log(`  ✓ Disabling ${device.name}`);
        device.isActive = false;
      }
    }

    console.log('✅ [POWERGRID] Optimization complete');
    this.emit('energy:optimized');
  }

  // Get energy report
  getEnergyReport() {
    const totalConsumption = this.getCurrentConsumption();
    const monthlyCost = this.getCurrentCost() * 730;

    return {
      currentConsumption: totalConsumption,
      currentCost: this.getCurrentCost(),
      estimatedMonthlyCost: monthlyCost,
      devices: Array.from(this.devices.values()),
      predictions: this.predictions,
    };
  }
}

export default POWERGRID;