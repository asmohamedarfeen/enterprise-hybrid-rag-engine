import React, { useState, useEffect, useRef } from 'react';
import { useWorkspace } from '../context/WorkspaceContext';
import { ApiService } from '../services/api';
import { Document, DocumentChunk } from '../types';
import { Upload, FileText, CheckCircle2, AlertCircle, Eye, Trash2, RefreshCw } from 'lucide-react';

export const DocumentManager: React.FC = () => {
  const { currentTenant, currentRole } = useWorkspace();
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [allowedRoles, setAllowedRoles] = useState<string[]>(['admin', 'engineering']);
  const [uploading, setUploading] = useState(false);
  const [feedback, setFeedback] = useState<{ type: 'success' | 'error'; message: string } | null>(null);
  const [inspectingDoc, setInspectingDoc] = useState<Document | null>(null);
  const [chunks, setChunks] = useState<DocumentChunk[]>([]);
  const [loadingChunks, setLoadingChunks] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchDocs = async () => {
    const list = await ApiService.getDocuments(currentTenant.id);
    setDocuments(list);
  };

  useEffect(() => {
    fetchDocs();
    setFeedback(null);
  }, [currentTenant]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    setUploading(true);
    setFeedback(null);

    try {
      const res = await ApiService.uploadDocument(selectedFile, allowedRoles, currentTenant.id);
      setFeedback({
        type: 'success',
        message: `Successfully uploaded "${selectedFile.name}". The document is being parsed, embedded, and indexed for tenant "${currentTenant.name}".`,
      });
      setSelectedFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      // Immediate fetch + delayed fetch to capture indexed status
      await fetchDocs();
      setTimeout(fetchDocs, 2000);
      setTimeout(fetchDocs, 5000);
    } catch (err: any) {
      console.error('Upload error:', err);
      setFeedback({
        type: 'error',
        message: err.message || 'Failed to upload document. Please verify network and server logs.',
      });
    } finally {
      setUploading(false);
    }
  };

  const inspectChunks = async (doc: Document) => {
    setInspectingDoc(doc);
    setLoadingChunks(true);
    const chunkList = await ApiService.getDocumentChunks(doc.id);
    setChunks(chunkList);
    setLoadingChunks(false);
  };

  return (
    <div className="flex-1 p-8 overflow-y-auto bg-slate-950 space-y-8">
      {/* Upload Box */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 shadow-sm space-y-5 max-w-4xl">
        <h2 className="text-base font-semibold text-white flex items-center gap-2">
          <Upload className="w-5 h-5 text-emerald-400" />
          Layout-Aware Document Ingestion Pipeline
        </h2>
        <p className="text-xs text-slate-400 leading-relaxed">
          Upload PDF, Markdown, CSV, or TXT documents. The layout-aware parser extracts hierarchical headings, preserves markdown tables, and writes 384-dimensional dense vectors and full-text lexical tokens to tenant <span className="font-semibold text-white">"{currentTenant.name}"</span>.
        </p>

        {feedback && (
          <div
            className={`p-3.5 rounded-xl border flex items-start gap-3 text-xs leading-relaxed ${
              feedback.type === 'success'
                ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
                : 'bg-rose-500/10 border-rose-500/30 text-rose-300'
            }`}
          >
            {feedback.type === 'success' ? (
              <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5 text-emerald-400" />
            ) : (
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5 text-rose-400" />
            )}
            <div>{feedback.message}</div>
          </div>
        )}

        <form onSubmit={handleUpload} className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <input
              ref={fileInputRef}
              type="file"
              onChange={(e) => {
                if (e.target.files && e.target.files[0]) {
                  setSelectedFile(e.target.files[0]);
                  setFeedback(null);
                }
              }}
              accept=".pdf,.md,.markdown,.csv,.txt"
              className="flex-1 text-sm text-slate-300 file:mr-4 file:py-2.5 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-emerald-600 file:text-white hover:file:bg-emerald-500 cursor-pointer bg-slate-950 border border-slate-800 p-2 rounded-lg"
            />
            <button
              type="submit"
              disabled={!selectedFile || uploading}
              className="px-6 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-sm font-semibold transition disabled:opacity-50 flex items-center justify-center gap-2 shrink-0"
            >
              {uploading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Ingesting...</span>
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4" />
                  <span>Upload & Ingest</span>
                </>
              )}
            </button>
          </div>

          {selectedFile && (
            <div className="text-xs text-slate-400 font-mono flex items-center gap-2">
              <span>Selected:</span>
              <span className="text-white font-medium">{selectedFile.name}</span>
              <span className="text-slate-500">({Math.round(selectedFile.size / 1024)} KB)</span>
            </div>
          )}

          {/* RBAC Role Permissions for Document */}
          <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400 pt-1">
            <span className="font-medium text-slate-300">Authorized RBAC Roles:</span>
            {['admin', 'engineering', 'finance', 'hr'].map((role) => {
              const checked = allowedRoles.includes(role);
              return (
                <label key={role} className="flex items-center gap-1.5 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={(e) => {
                      if (e.target.checked) setAllowedRoles([...allowedRoles, role]);
                      else setAllowedRoles(allowedRoles.filter((r) => r !== role));
                    }}
                    className="rounded border-slate-700 text-emerald-500 focus:ring-0"
                  />
                  <span className="capitalize text-slate-300 font-medium">{role}</span>
                </label>
              );
            })}
          </div>
        </form>
      </div>

      {/* Document Inventory Table */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 shadow-sm space-y-4 max-w-4xl">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <FileText className="w-5 h-5 text-emerald-400" />
            Tenant Document Repository ({documents.length})
          </h2>
          <button
            onClick={fetchDocs}
            className="text-xs text-slate-400 hover:text-white flex items-center gap-1 transition"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="text-[11px] uppercase tracking-wider text-slate-500 border-b border-slate-800">
              <tr>
                <th className="py-2.5 px-3">File Name</th>
                <th className="py-2.5 px-3">Format</th>
                <th className="py-2.5 px-3">Chunks</th>
                <th className="py-2.5 px-3">Status</th>
                <th className="py-2.5 px-3">Uploaded</th>
                <th className="py-2.5 px-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {documents.map((doc) => (
                <tr key={doc.id} className="hover:bg-slate-850/60 transition">
                  <td className="py-3 px-3 font-medium text-white flex items-center gap-2">
                    <FileText className="w-4 h-4 text-emerald-400 shrink-0" />
                    <span className="truncate max-w-[200px]">{doc.file_name}</span>
                  </td>
                  <td className="py-3 px-3 uppercase text-slate-400">{doc.file_type}</td>
                  <td className="py-3 px-3 text-emerald-400 font-bold">{doc.total_chunks}</td>
                  <td className="py-3 px-3">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] uppercase font-semibold border ${
                        doc.status === 'indexed'
                          ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                          : doc.status === 'processing'
                          ? 'bg-amber-500/15 text-amber-300 border-amber-500/30 animate-pulse'
                          : 'bg-rose-500/15 text-rose-300 border-rose-500/30'
                      }`}
                    >
                      {doc.status}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-slate-500">
                    {new Date(doc.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </td>
                  <td className="py-3 px-3 text-right">
                    <button
                      onClick={() => inspectChunks(doc)}
                      className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 transition text-[11px] inline-flex items-center gap-1 font-sans font-medium"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      Inspect Chunks
                    </button>
                  </td>
                </tr>
              ))}
              {documents.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-500 font-sans">
                    No documents indexed yet for tenant "{currentTenant.name}". Select a file above to upload.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Chunk Inspector Modal */}
      {inspectingDoc && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-6">
          <div className="bg-slate-900 border border-slate-700 w-full max-w-3xl rounded-2xl p-6 shadow-2xl flex flex-col max-h-[85vh] space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-base font-semibold text-white">
                  Chunk Inspector: {inspectingDoc.file_name}
                </h3>
                <p className="text-xs text-slate-400 font-mono">
                  Total Chunks: {chunks.length} | Target Tenant: {currentTenant.slug}
                </p>
              </div>
              <button
                onClick={() => setInspectingDoc(null)}
                className="text-slate-400 hover:text-white px-2 py-1 rounded text-sm"
              >
                ✕ Close
              </button>
            </div>

            <div className="flex-1 overflow-y-auto space-y-3 pr-2">
              {loadingChunks ? (
                <div className="p-8 text-center text-slate-400 text-sm">Loading chunks...</div>
              ) : chunks.length === 0 ? (
                <div className="p-8 text-center text-slate-500 text-sm">No chunks found for this document.</div>
              ) : (
                chunks.map((c) => (
                  <div key={c.id} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-mono text-emerald-400 font-semibold">
                        Chunk #{c.chunk_index} | Page {c.page_number}
                      </span>
                      <span className="text-slate-400 text-[11px]">{c.section_header}</span>
                    </div>
                    <pre className="text-xs text-slate-300 font-mono whitespace-pre-wrap leading-relaxed bg-slate-900/60 p-2.5 rounded border border-slate-800/80">
                      {c.text}
                    </pre>
                    <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono">
                      <span>Roles: {c.allowed_roles.join(', ')}</span>
                      <span>UUID: {c.id.slice(0, 8)}...</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
