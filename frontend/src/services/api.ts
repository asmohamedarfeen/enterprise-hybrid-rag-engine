import { Tenant, Document, DocumentChunk, ChatMessage, MetricRecord } from '../types';

const API_BASE = '/api/v1';

export class ApiService {
  private static token: string | null = typeof window !== 'undefined' ? localStorage.getItem('rag_jwt_token') : null;
  private static currentTenantId: string = 'tenant-acme-uuid-001';
  private static currentRole: string = 'engineering';

  static setToken(token: string) {
    this.token = token;
    if (typeof window !== 'undefined') {
      localStorage.setItem('rag_jwt_token', token);
    }
  }

  static setContext(tenantId: string, role: string) {
    this.currentTenantId = tenantId;
    this.currentRole = role;
  }

  private static getHeaders(tenantId?: string): HeadersInit {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      'X-Tenant-Id': tenantId || this.currentTenantId,
      'X-User-Role': this.currentRole,
    };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    return headers;
  }

  static async login(email: string, role: string, tenantId: string): Promise<string> {
    try {
      this.setContext(tenantId, role);
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password: 'Password123!' }),
      });
      if (res.ok) {
        const data = await res.json();
        this.setToken(data.access_token);
        return data.access_token;
      } else {
        const err = await res.json().catch(() => ({}));
        console.warn('Login response:', err);
      }
    } catch (e) {
      console.warn('API login network error:', e);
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
      console.warn('Failed to fetch documents:', e);
    }
    return [];
  }

  static async uploadDocument(file: File, allowedRoles: string[], tenantId: string): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('allowed_roles', allowedRoles.join(','));

    const headers: Record<string, string> = {
      'X-Tenant-Id': tenantId || this.currentTenantId,
      'X-User-Role': this.currentRole,
    };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      const message = errorData.detail || `Upload failed with HTTP status ${res.status}`;
      throw new Error(message);
    }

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
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      throw new Error(errorData.detail || 'Query failed');
    }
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
