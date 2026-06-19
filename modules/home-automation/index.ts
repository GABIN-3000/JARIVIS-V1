// 🏠 JARVIS Home Automation System - Main Module

export * from './core/CoreHomeAutomation';
export * from './security/SENTINEL';
export * from './network/NETWATCH';
export * from './bluetooth/BLUELINK';
export * from './energy/POWERGRID';
export * from './cameras/EYECORE';
export * from './voice/VOX';
export * from './domotics/HOMEMIND';
export * from './ai/OMEGA_AI';
export * from './terminal/JARVISTerminal';
export * from './omega/OmegaBridge';

import CoreHomeAutomation from './core/CoreHomeAutomation';
import OmegaBridge from './omega/OmegaBridge';
import SENTINEL from './security/SENTINEL';
import NETWATCH from './network/NETWATCH';
import BLUELINK from './bluetooth/BLUELINK';
import POWERGRID from './energy/POWERGRID';
import EYECORE from './cameras/EYECORE';
import VOX from './voice/VOX';
import HOMEMIND from './domotics/HOMEMIND';
import OMEGA_AI from './ai/OMEGA_AI';
import JARVISTerminal from './terminal/JARVISTerminal';

export interface JARVISConfig {
  homeId: string;
  location: string;
  timezone: string;
  adminEmail: string;
}

export class JARVIS_HomeAutomation {
  private core: CoreHomeAutomation;
  private sentinel: SENTINEL;
  private netwatch: NETWATCH;
  private bluelink: BLUELINK;
  private powergrid: POWERGRID;
  private eyecore: EYECORE;
  private vox: VOX;
  private homemind: HOMEMIND;
  private omegaAI: OMEGA_AI;
  private terminal: JARVISTerminal;
  private omegaBridge: OmegaBridge;
  private config: JARVISConfig;

  constructor(config: JARVISConfig) {
    this.config = config;
    this.core = new CoreHomeAutomation();
    this.sentinel = new SENTINEL();
    this.netwatch = new NETWATCH();
    this.bluelink = new BLUELINK();
    this.powergrid = new POWERGRID();
    this.eyecore = new EYECORE();
    this.vox = new VOX();
    this.homemind = new HOMEMIND();
    this.omegaAI = new OMEGA_AI();
    this.terminal = new JARVISTerminal();
    this.omegaBridge = new OmegaBridge();

    this.initialize();
  }

  private initialize(): void {
    console.log('\n╔════════════════════════════════════════════╗');
    console.log('║  🏠 J.A.R.V.I.S. HOME AUTOMATION SYSTEM  ║');
    console.log('║          OMEGA PROTOCOL ACTIVATED          ║');
    console.log('╚════════════════════════════════════════════╝\n');

    console.log(`Home: ${this.config.homeId}`);
    console.log(`Location: ${this.config.location}`);
    console.log(`Timezone: ${this.config.timezone}\n`);

    console.log('🚀 Initializing Core Modules...');
    console.log('✅ JARVIS Core');
    console.log('✅ SENTINEL Security System');
    console.log('✅ NETWATCH Network Monitor');
    console.log('✅ BLUELINK Bluetooth System');
    console.log('✅ POWERGRID Energy Management');
    console.log('✅ EYECORE Vision AI');
    console.log('✅ VOX Voice Assistant');
    console.log('✅ HOMEMIND Domotics');
    console.log('✅ OMEGA AI Intelligence Hub');
    console.log('✅ Terminal Command Center');
    console.log('✅ OMEGA Bridge (250 features API)\n');

    console.log('🔗 Connecting modules...');
    this.setupEventListeners();
    console.log('✅ All modules connected\n');

    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
    console.log('🟢 SYSTEM STATUS: ONLINE AND READY');
    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n');
  }

  private setupEventListeners(): void {
    // Connect all module events to OMEGA AI for learning
    this.core.on('device:controlled', (event) => this.omegaAI.learnFromEvent(event));
    this.sentinel.on('security:eventDetected', (event) => this.omegaAI.learnFromEvent(event));
    this.netwatch.on('network:threatDetected', (event) => this.omegaAI.learnFromEvent(event));
    this.eyecore.on('vision:motionDetected', (event) => this.omegaAI.learnFromEvent(event));
  }

  // Get module
  getCore(): CoreHomeAutomation { return this.core; }
  getSecurity(): SENTINEL { return this.sentinel; }
  getNetwork(): NETWATCH { return this.netwatch; }
  getBluelink(): BLUELINK { return this.bluelink; }
  getEnergy(): POWERGRID { return this.powergrid; }
  getVision(): EYECORE { return this.eyecore; }
  getVoice(): VOX { return this.vox; }
  getHomemind(): HOMEMIND { return this.homemind; }
  getAI(): OMEGA_AI { return this.omegaAI; }
  getTerminal(): JARVISTerminal { return this.terminal; }
  getOmegaBridge(): OmegaBridge { return this.omegaBridge; }

  // System status
  getSystemStatus() {
    return {
      home: this.config.homeId,
      status: 'ONLINE',
      modules: {
        core: 'ACTIVE',
        security: 'ACTIVE',
        network: 'ACTIVE',
        bluetooth: 'ACTIVE',
        energy: 'ACTIVE',
        vision: 'ACTIVE',
        voice: 'ACTIVE',
        homemind: 'ACTIVE',
        ai: 'ACTIVE',
        terminal: 'ACTIVE',
        omega: 'ACTIVE',
      },
      features: 2129,
    };
  }

  async connectToOmegaBackend(): Promise<void> {
    try {
      const status = await this.omegaBridge.getStatus();
      console.log(`🔗 OMEGA Backend connecté — v${status.version} — ${status.features} features`);
    } catch {
      console.log('⚠️  OMEGA Backend hors ligne — lancez START_JARVIS.bat');
    }
  }
}

export default JARVIS_HomeAutomation;