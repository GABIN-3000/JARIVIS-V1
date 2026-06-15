// 📹 EYECORE - Advanced Camera & Vision AI System
import { EventEmitter } from 'events';

export interface CameraFeed {
  id: string;
  name: string;
  location: string;
  resolution: string;
  fps: number;
  isRecording: boolean;
  lastMotion: Date | null;
}

export interface DetectionEvent {
  id: string;
  cameraId: string;
  type: 'person' | 'unknown' | 'package' | 'animal' | 'vehicle' | 'fire' | 'motion';
  confidence: number; // 0-100
  timestamp: Date;
  imageUrl: string;
}

export interface VideoClip {
  id: string;
  cameraId: string;
  startTime: Date;
  endTime: Date;
  duration: number; // seconds
  fileSize: number; // MB
  description: string;
}

export class EYECORE extends EventEmitter {
  private cameras: Map<string, CameraFeed> = new Map();
  private detectionEvents: DetectionEvent[] = [];
  private videoClips: VideoClip[] = [];
  private facialDatabase: Map<string, string> = new Map(); // face -> name

  constructor() {
    super();
    console.log('📹 [EYECORE] Camera & Vision AI System Initialized');
  }

  // Register camera
  registerCamera(camera: CameraFeed): void {
    this.cameras.set(camera.id, camera);
    console.log(`📹 [EYECORE] Camera registered: ${camera.name} (${camera.resolution} @ ${camera.fps}fps)`);
    this.emit('camera:registered', camera);
  }

  // Detect person
  async detectPerson(cameraId: string, confidence: number = 95): Promise<void> {
    const camera = this.cameras.get(cameraId);
    if (!camera) return;

    const event: DetectionEvent = {
      id: `DET-${Date.now()}`,
      cameraId,
      type: 'person',
      confidence,
      timestamp: new Date(),
      imageUrl: `camera-${cameraId}-${Date.now()}.jpg`,
    };

    this.detectionEvents.push(event);
    console.log(`👤 [EYECORE] Person detected in ${camera.name} (${confidence}% confidence)`);
    this.emit('vision:personDetected', event);
  }

  // Facial recognition
  async recognizeFace(cameraId: string, faceId: string): Promise<string | null> {
    const knownName = this.facialDatabase.get(faceId);
    
    if (knownName) {
      console.log(`👤 [EYECORE] Recognized: ${knownName}`);
      this.emit('vision:faceRecognized', { cameraId, name: knownName });
    } else {
      console.log(`❓ [EYECORE] Unknown person detected`);
      this.emit('vision:unknownPersonDetected', { cameraId });
    }

    return knownName || null;
  }

  // Detect unknown person
  async detectUnknown(cameraId: string): Promise<void> {
    const camera = this.cameras.get(cameraId);
    if (!camera) return;

    const event: DetectionEvent = {
      id: `DET-${Date.now()}`,
      cameraId,
      type: 'unknown',
      confidence: 85,
      timestamp: new Date(),
      imageUrl: `camera-${cameraId}-${Date.now()}.jpg`,
    };

    this.detectionEvents.push(event);
    console.log(`⚠️ [EYECORE] Unknown person detected in ${camera.name}`);
    this.emit('vision:unknownPersonDetected', event);
  }

  // Detect package delivery
  async detectPackage(cameraId: string): Promise<void> {
    const camera = this.cameras.get(cameraId);
    if (!camera) return;

    const event: DetectionEvent = {
      id: `DET-${Date.now()}`,
      cameraId,
      type: 'package',
      confidence: 92,
      timestamp: new Date(),
      imageUrl: `camera-${cameraId}-${Date.now()}.jpg`,
    };

    this.detectionEvents.push(event);
    console.log(`📦 [EYECORE] Package delivery detected at ${camera.name}`);
    this.emit('vision:packageDetected', event);
  }

  // Detect motion
  async detectMotion(cameraId: string): Promise<void> {
    const camera = this.cameras.get(cameraId);
    if (!camera) return;

    camera.lastMotion = new Date();

    const event: DetectionEvent = {
      id: `DET-${Date.now()}`,
      cameraId,
      type: 'motion',
      confidence: 100,
      timestamp: new Date(),
      imageUrl: `camera-${cameraId}-${Date.now()}.jpg`,
    };

    this.detectionEvents.push(event);
    this.emit('vision:motionDetected', event);
  }

  // Record video clip
  async recordClip(cameraId: string, duration: number): Promise<VideoClip> {
    const clip: VideoClip = {
      id: `CLIP-${Date.now()}`,
      cameraId,
      startTime: new Date(),
      endTime: new Date(Date.now() + duration * 1000),
      duration,
      fileSize: (duration * 25) / 1000, // Approximate
      description: `Video clip from camera ${cameraId}`,
    };

    this.videoClips.push(clip);
    console.log(`🎥 [EYECORE] Recording clip: ${duration}s (${clip.fileSize.toFixed(2)}MB)`);
    this.emit('vision:clipRecorded', clip);
    return clip;
  }

  // Search video by time
  async searchVideoByTime(cameraId: string, time: Date): Promise<VideoClip | null> {
    const clip = this.videoClips.find(c => 
      c.cameraId === cameraId && c.startTime <= time && c.endTime >= time
    );

    if (clip) {
      console.log(`🔍 [EYECORE] Found video clip at ${time.toLocaleTimeString()}`);
    }

    return clip || null;
  }

  // Add known face
  addKnownFace(faceId: string, name: string): void {
    this.facialDatabase.set(faceId, name);
    console.log(`✅ [EYECORE] Added face to database: ${name}`);
  }

  // Get detection summary
  getDetectionSummary() {
    const peopleDetections = this.detectionEvents.filter(e => e.type === 'person').length;
    const unknownDetections = this.detectionEvents.filter(e => e.type === 'unknown').length;
    const packageDetections = this.detectionEvents.filter(e => e.type === 'package').length;

    return {
      totalDetections: this.detectionEvents.length,
      people: peopleDetections,
      unknown: unknownDetections,
      packages: packageDetections,
      recentEvents: this.detectionEvents.slice(-10),
    };
  }
}

export default EYECORE;