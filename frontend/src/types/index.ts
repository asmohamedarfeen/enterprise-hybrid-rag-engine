export interface Tenant {
  id: string;
  name: string;
  slug: string;
  created_at: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: 'admin' | 'engineering' | 'finance' | 'hr';
  tenant_id: string;
}

export interface Document {
  id: string;
  tenant_id: string;
  file_name: string;
  file_type: string;
  file_size: number;
  status: 'uploaded' | 'processing' | 'indexed' | 'failed';
  total_pages: number;
  total_chunks: number;
  created_at: string;
}

export interface DocumentChunk {
  id: string;
  document_id: string;
  tenant_id: string;
  chunk_index: number;
  page_number: number;
  section_header: string;
  text: string;
  allowed_roles: string[];
  created_at: string;
}

export interface Citation {
  citation_id: string;
  chunk_id: string;
  document_name: string;
  page_number: number;
  quote: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  grounded?: boolean;
  confidence_score?: number;
  refusal?: boolean;
  latency_ms?: number;
  retrieval_mode?: string;
  timestamp: string;
}

export interface MetricRecord {
  retrieval_mode: string;
  total_evaluated: number;
  recall_at_5: number;
  mrr_at_5: number;
  refusal_accuracy: number;
  p50_latency_ms: number;
  p95_latency_ms: number;
  cost_per_1k_queries_usd: number;
}
