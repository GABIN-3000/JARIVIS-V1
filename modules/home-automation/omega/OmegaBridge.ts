/**
 * 🧠 OMEGA Bridge — Backend Python OMEGA MEGA (2129+ features, multi-tenant)
 */

export interface OmegaFeature {
  id: number;
  name: string;
  subsystem: string;
  status: string;
}

export interface OmegaStatus {
  version: string;
  features: number;
  status: string;
  subsystems: Record<string, unknown>;
}

const API_BASE = process.env.JARVIS_API_URL || 'http://localhost:8000';

async function omegaFetch<T>(path: string, method = 'GET', body?: unknown): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`OMEGA API error: ${res.status}`);
  return res.json() as Promise<T>;
}

export class OmegaBridge {
  // ─── Status ───────────────────────────────────────────────
  async getStatus(): Promise<OmegaStatus> {
    return omegaFetch('/api/omega/status');
  }

  async getFeatures(): Promise<{ count: number; features: OmegaFeature[] }> {
    return omegaFetch('/api/omega/features');
  }

  async getTimeline(limit = 50, subsystem?: string): Promise<{ timeline: unknown[] }> {
    const q = subsystem ? `&subsystem=${subsystem}` : '';
    return omegaFetch(`/api/omega/timeline?limit=${limit}${q}`);
  }

  // ─── SENTINEL ─────────────────────────────────────────────
  async arm(): Promise<unknown> { return omegaFetch('/api/omega/sentinel/arm', 'POST', {}); }
  async disarm(code: string): Promise<unknown> { return omegaFetch('/api/omega/sentinel/disarm', 'POST', { code }); }
  async panic(phrase = 'JARVIS, code rouge'): Promise<unknown> { return omegaFetch('/api/omega/sentinel/panic', 'POST', { phrase }); }
  async securityScore(): Promise<unknown> { return omegaFetch('/api/omega/sentinel/score', 'POST', {}); }
  async fireProtocol(location: string): Promise<unknown> { return omegaFetch('/api/omega/sentinel/fire', 'POST', { location }); }

  // ─── HOMEMIND ─────────────────────────────────────────────
  async activateScene(scene: 'cinema' | 'wake' | 'child_sleep' | 'party' | 'work' | 'sport' | 'departure' | 'arrival'): Promise<unknown> {
    return omegaFetch(`/api/omega/homemind/scene/${scene}`, 'POST', {});
  }

  // ─── POWERGRID ────────────────────────────────────────────
  async energyReport(): Promise<unknown> { return omegaFetch('/api/omega/powergrid/report'); }

  // ─── NETWATCH ─────────────────────────────────────────────
  async networkScan(): Promise<unknown> { return omegaFetch('/api/omega/netwatch/scan', 'POST', {}); }

  // ─── VOX / AI ─────────────────────────────────────────────
  async voiceCommand(text: string): Promise<unknown> { return omegaFetch('/api/omega/vox/command', 'POST', { text }); }
  async aiChat(message: string, context = ''): Promise<{ response: string }> { return omegaFetch('/api/omega/ai/chat', 'POST', { message, context }); }
  async morningBriefing(): Promise<unknown> { return omegaFetch('/api/omega/ai/briefing'); }

  // ─── System ───────────────────────────────────────────────
  async doctor(): Promise<unknown> { return omegaFetch('/api/omega/doctor'); }
  async executeFeature(featureId: number, tenantId?: string, params?: Record<string, unknown>): Promise<unknown> {
    return omegaFetch(`/api/omega/feature/${featureId}/execute`, 'POST', { tenant_id: tenantId, params });
  }

  async searchFeatures(query: string, limit = 50): Promise<{ features: OmegaFeature[] }> {
    return omegaFetch(`/api/omega/features?q=${encodeURIComponent(query)}&limit=${limit}`);
  }

  async listTenants(): Promise<{ tenants: Array<{ id: string; name: string; slug: string }> }> {
    return omegaFetch('/api/tenants');
  }

  async activateTenant(tenantId: string): Promise<unknown> {
    return omegaFetch(`/api/tenants/${tenantId}/activate`, 'POST', {});
  }

  async howItWorks(): Promise<unknown> { return omegaFetch('/api/omega/how-it-works'); }
  async bootstrap(): Promise<unknown> { return omegaFetch('/api/omega/bootstrap', 'POST', {}); }
}

export default OmegaBridge;
