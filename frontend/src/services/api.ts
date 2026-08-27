import { Tenant, Document, DocumentChunk, ChatMessage, MetricRecord } from '../types';

const API_BASE = '/api/v1';

export class ApiService {
  private static token: string | null = null;

  static setToken(token: string) {
    this.token = token;
  }

  private static getHeaders(tenantId?: string): HeadersInit {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    if (tenantId) {
      headers['X-Tenant-Id'] = tenantId;
    }
    return headers;
  }

  static async login(email: string, role: string, tenantId: string): Promise<string> {
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password: 'Password123!' }),
      });
      if (res.ok) {
        const data = await res.json();
        this.token = data.access_token;
        return data.access_token;
      }
    } catch (e) {
      console.warn('API login fallback:', e);
    }
    return '';
  }

  static async getTenants(): Promise<Tenant[]> {
    try {
      const res = await fetch(`${API_BASE}/tenants/`);
      if (res.ok) return await res.json();
    } catch (e) {
      console.warn(e);
    }
    return [
      { id: 'tenant-acme-uuid-001', name: 'Acme Corporation', slug: 'acme', created_at: new Date().toISOString() },
      { id: 'tenant-globex-uuid-002', name: 'Globex Industries', slug: 'globex', created_at: new Date().toISOString() },
    ];
  }

  static async getDocuments(tenantId: string): Promise<Document[]> {
    try {
      const res = await fetch(`${API_BASE}/documents/`, {
        headers: this.getHeaders(tenantId),
      });
      if (res.ok) return await res.json();
    } catch (e) {
      console.warn(e);
    }
    return [];
  }

  static async uploadDocument(file: File, allowedRoles: string[], tenantId: string): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('allowed_roles', allowedRoles.join(','));

    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      headers: {
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
      },
      body: formData,
    });
    return await res.json();
  }

  static async getDocumentChunks(documentId: string): Promise<DocumentChunk[]> {
    try {
      const res = await fetch(`${API_BASE}/documents/${documentId}/chunks`, {
        headers: this.getHeaders(),
      });
      if (res.ok) return await res.json();
    } catch (e) {
      console.warn(e);
    }
    return [];
  }

  static async queryKnowledgeBase(
    query: string,
    retrievalMode: string = 'production'
  ): Promise<any> {
    const res = await fetch(`${API_BASE}/generation/query`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: JSON.stringify({
        query,
        retrieval_mode: retrievalMode,
        top_k: 5,
      }),
    });
    return await res.json();
  }

  static async getLatestEvals(): Promise<MetricRecord[]> {
    try {
      const res = await fetch(`${API_BASE}/evals/latest`, {
        headers: this.getHeaders(),
      });
      if (res.ok) return await res.json();
    } catch (e) {
      console.warn(e);
    }
    return [];
  }

  static async runEvals(): Promise<MetricRecord[]> {
    const res = await fetch(`${API_BASE}/evals/run?sample_size=50`, {
      method: 'POST',
      headers: this.getHeaders(),
    });
    const data = await res.json();
    return data.results || [];
  }
}
