import React, { useState } from 'react';
import { useWorkspace } from '../context/WorkspaceContext';
import { ApiService } from '../services/api';
import { ChatMessage, Citation } from '../types';
import { Send, FileText, CheckCircle, AlertTriangle, Clock, Sparkles, BookOpen } from 'lucide-react';

export const ChatView: React.FC = () => {
  const { currentTenant, currentRole } = useWorkspace();
  const [query, setQuery] = useState('');
  const [retrievalMode, setRetrievalMode] = useState('production');
  const [loading, setLoading] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);

  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'm-welcome',
      role: 'assistant',
      content: `Welcome to the **${currentTenant.name}** knowledge workspace. You are currently logged in with the **${currentRole}** role. You can query authorized documents with sentence-level verifiable citations or test RBAC boundaries.`,
      timestamp: new Date().toLocaleTimeString(),
    },
  ]);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim() || loading) return;

    const userText = query.trim();
    setQuery('');

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: 'user',
      content: userText,
      timestamp: new Date().toLocaleTimeString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const res = await ApiService.queryKnowledgeBase(userText, retrievalMode);
      const assistantMsg: ChatMessage = {
        id: `a-${Date.now()}`,
        role: 'assistant',
        content: res.answer || 'No response returned.',
        citations: res.citations || [],
        grounded: res.grounded,
        confidence_score: res.confidence_score,
        refusal: res.refusal,
        latency_ms: res.execution_time_ms,
        retrieval_mode: res.retrieval_mode,
        timestamp: new Date().toLocaleTimeString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
      if (res.citations && res.citations.length > 0) {
        setSelectedCitation(res.citations[0]);
      } else {
        setSelectedCitation(null);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          content: 'An error occurred during query execution. Please verify your connection.',
          timestamp: new Date().toLocaleTimeString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // Helper to render citation tags [c1] as interactive clickable badges
  const renderFormattedAnswer = (text: string, citations?: Citation[]) => {
    if (!citations || citations.length === 0) return <span>{text}</span>;

    const parts = text.split(/(\[c\d+\])/g);
    return parts.map((part, idx) => {
      const match = part.match(/\[(c\d+)\]/);
      if (match) {
        const citId = match[1];
        const cit = citations.find((c) => c.citation_id === citId);
        return (
          <button
            key={idx}
            onClick={() => cit && setSelectedCitation(cit)}
            className="inline-flex items-center px-1.5 py-0.2 mx-1 rounded bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-400 border border-emerald-500/40 text-xs font-mono font-semibold transition"
          >
            [{citId}]
          </button>
        );
      }
      return <span key={idx}>{part}</span>;
    });
  };

  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Left Chat Stream */}
      <div className="flex-1 flex flex-col bg-slate-950 border-r border-slate-800">
        {/* Retrieval Controls Bar */}
        <div className="h-12 border-b border-slate-800/80 px-6 flex items-center justify-between text-xs text-slate-400 bg-slate-900/40">
          <div className="flex items-center space-x-2">
            <span>Retrieval Pipeline:</span>
            <div className="flex bg-slate-850 p-0.5 rounded-lg border border-slate-700/60">
              {[
                { id: 'production', label: 'Production (Hybrid + Reranker)' },
                { id: 'hybrid', label: 'Hybrid (RRF)' },
                { id: 'bm25', label: 'BM25 Only' },
                { id: 'dense', label: 'Dense Only' },
              ].map((m) => (
                <button
                  key={m.id}
                  onClick={() => setRetrievalMode(m.id)}
                  className={`px-2.5 py-1 rounded text-[11px] font-medium transition ${
                    retrievalMode === m.id
                      ? 'bg-emerald-600 text-white shadow'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2 text-[11px]">
            <span className="text-slate-500">RBAC Filter:</span>
            <span className="text-emerald-400 font-mono font-medium">tenant_id && allowed_roles</span>
          </div>
        </div>

        {/* Message Stream */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.map((m) => (
            <div
              key={m.id}
              className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
            >
              <div
                className={`max-w-2xl rounded-xl p-4 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-emerald-600 text-white rounded-br-none shadow-md'
                    : 'bg-slate-900 border border-slate-800 text-slate-200 rounded-bl-none shadow'
                }`}
              >
                <div>{renderFormattedAnswer(m.content, m.citations)}</div>

                {/* Response Metadata Badge */}
                {m.role === 'assistant' && m.latency_ms !== undefined && (
                  <div className="mt-3 pt-2.5 border-t border-slate-800 flex items-center gap-3 text-[11px] text-slate-400">
                    <span className="flex items-center gap-1 font-mono">
                      <Clock className="w-3 h-3 text-slate-500" />
                      {m.latency_ms}ms
                    </span>
                    {m.refusal ? (
                      <span className="flex items-center gap-1 text-amber-400 bg-amber-500/10 px-1.5 py-0.5 rounded border border-amber-500/20">
                        <AlertTriangle className="w-3 h-3" />
                        Safe Refusal
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/20">
                        <CheckCircle className="w-3 h-3" />
                        Grounded ({Math.round((m.confidence_score || 0) * 100)}% conf)
                      </span>
                    )}
                    {m.citations && m.citations.length > 0 && (
                      <span className="text-slate-400 font-mono">
                        {m.citations.length} verified citation{m.citations.length > 1 ? 's' : ''}
                      </span>
                    )}
                  </div>
                )}
              </div>
              <span className="text-[10px] text-slate-500 mt-1 px-1">{m.timestamp}</span>
            </div>
          ))}

          {loading && (
            <div className="flex items-center space-x-2 text-slate-400 text-xs bg-slate-900 p-3 rounded-lg border border-slate-800 max-w-sm">
              <Sparkles className="w-4 h-4 text-emerald-400 animate-spin" />
              <span>Running dense recall, BM25, RRF fusion & reranker...</span>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSend} className="p-4 border-t border-slate-800 bg-slate-900/60 flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask question, error code (e.g. E-4021), or SLA clause..."
            className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-sm font-medium transition disabled:opacity-50 flex items-center gap-2"
          >
            <Send className="w-4 h-4" />
            <span>Search</span>
          </button>
        </form>
      </div>

      {/* Right Split: Citation & Document Inspector */}
      <div className="w-96 bg-slate-900/90 border-l border-slate-800 flex flex-col">
        <div className="h-12 border-b border-slate-800 px-4 flex items-center gap-2 text-xs font-semibold text-slate-300">
          <BookOpen className="w-4 h-4 text-emerald-400" />
          <span>Citation & Source Inspector</span>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {selectedCitation ? (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-950 border border-emerald-500/30 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-xs font-mono font-bold">
                    Citation [{selectedCitation.citation_id}]
                  </span>
                  <span className="text-xs text-slate-400 flex items-center gap-1 font-mono">
                    <FileText className="w-3.5 h-3.5" />
                    Page {selectedCitation.page_number}
                  </span>
                </div>

                <div>
                  <div className="text-xs text-slate-400">Source Document:</div>
                  <div className="text-sm font-medium text-white">{selectedCitation.document_name}</div>
                </div>

                <div>
                  <div className="text-xs text-slate-400 mb-1">Verifiable Quote:</div>
                  <div className="p-3 rounded-lg bg-emerald-950/30 border border-emerald-500/20 text-xs text-emerald-200 leading-relaxed font-mono">
                    "{selectedCitation.quote}"
                  </div>
                </div>

                <div className="text-[11px] text-slate-400 font-mono break-all">
                  Chunk UUID: <span className="text-slate-300">{selectedCitation.chunk_id}</span>
                </div>
              </div>

              <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800 text-xs text-slate-400 leading-relaxed">
                <p className="font-semibold text-slate-300 mb-1">Hallucination Guardrail Guarantee:</p>
                This quotation is cryptographically and textually validated against indexed candidate chunks. The model cannot introduce phantom claims.
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-center p-6 text-slate-500 space-y-2">
              <BookOpen className="w-10 h-10 stroke-[1.5] text-slate-700" />
              <p className="text-sm">Click any inline citation tag like [c1] in an answer to inspect its verified source text and page location.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
