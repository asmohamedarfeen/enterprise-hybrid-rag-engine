import React, { useState, useEffect } from 'react';
import { ApiService } from '../services/api';
import { MetricRecord } from '../types';
import { BarChart3, RefreshCw, Zap, ShieldCheck, CheckCircle, Percent } from 'lucide-react';

export const EvalMetricsView: React.FC = () => {
  const [metrics, setMetrics] = useState<MetricRecord[]>([]);
  const [running, setRunning] = useState(false);

  const fetchMetrics = async () => {
    const data = await ApiService.getLatestEvals();
    setMetrics(data);
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  const handleRunEvals = async () => {
    setRunning(true);
    try {
      const results = await ApiService.runEvals();
      setMetrics(results);
    } catch (err) {
      console.error(err);
    } finally {
      setRunning(false);
    }
  };

  const getModeTitle = (mode: string) => {
    switch (mode) {
      case 'dense':
        return '1. Dense Vector Search Only (Baseline)';
      case 'bm25':
        return '2. BM25 Keyword Search Only (Lexical)';
      case 'hybrid':
        return '3. Hybrid (Dense + BM25 RRF)';
      case 'production':
        return '4. Production (Hybrid + Cross-Encoder Reranker)';
      default:
        return mode;
    }
  };

  return (
    <div className="flex-1 p-8 overflow-y-auto bg-slate-950 space-y-8">
      {/* Top Banner */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 shadow-sm flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-emerald-400" />
            Automated RAG Evaluation & Regression Harness
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Evaluates 50+ curated golden dataset queries (conceptual, exact error codes, multi-hop, and adversarial trap questions) across all 4 retrieval configurations.
          </p>
        </div>

        <button
          onClick={handleRunEvals}
          disabled={running}
          className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold flex items-center gap-2 transition disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${running ? 'animate-spin' : ''}`} />
          {running ? 'Running 50-Query Suite...' : 'Trigger Benchmark Suite'}
        </button>
      </div>

      {/* 4 Pipeline Comparative Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((m) => {
          const isProduction = m.retrieval_mode === 'production';
          return (
            <div
              key={m.retrieval_mode}
              className={`p-5 rounded-2xl bg-slate-900 border transition ${
                isProduction
                  ? 'border-emerald-500/50 shadow-lg shadow-emerald-500/5 bg-gradient-to-b from-slate-900 to-emerald-950/20'
                  : 'border-slate-800'
              } space-y-4`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono font-semibold text-slate-300">
                  {m.retrieval_mode.toUpperCase()}
                </span>
                {isProduction && (
                  <span className="px-2 py-0.5 rounded-full text-[10px] bg-emerald-500/20 text-emerald-300 font-semibold border border-emerald-500/30">
                    Production
                  </span>
                )}
              </div>

              <div className="text-sm font-semibold text-white leading-tight">
                {getModeTitle(m.retrieval_mode)}
              </div>

              <div className="space-y-2 pt-2 border-t border-slate-800/80 text-xs font-mono">
                <div className="flex justify-between">
                  <span className="text-slate-400">Recall@5:</span>
                  <span className="font-bold text-emerald-400">{(m.recall_at_5 * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">MRR@5:</span>
                  <span className="font-bold text-white">{m.mrr_at_5.toFixed(3)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Refusal Accuracy:</span>
                  <span
                    className={`font-bold ${
                      m.refusal_accuracy >= 0.9 ? 'text-emerald-400' : 'text-amber-400'
                    }`}
                  >
                    {(m.refusal_accuracy * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">P50 Latency:</span>
                  <span className="text-slate-200">{m.p50_latency_ms.toFixed(1)}ms</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Cost / 1k Queries:</span>
                  <span className="text-emerald-400 font-semibold">${m.cost_per_1k_queries_usd.toFixed(2)}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Full Benchmark Comparison Table */}
      <div className="p-6 rounded-2xl bg-slate-900 border border-slate-800 shadow-sm space-y-4">
        <h3 className="text-sm font-semibold text-white">Full Comparative Benchmark Report</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300 font-mono">
            <thead className="text-[11px] uppercase tracking-wider text-slate-500 border-b border-slate-800">
              <tr>
                <th className="py-2.5 px-3">Retrieval Pipeline</th>
                <th className="py-2.5 px-3">Recall@5</th>
                <th className="py-2.5 px-3">MRR@5</th>
                <th className="py-2.5 px-3">Refusal Accuracy</th>
                <th className="py-2.5 px-3">P50 Latency</th>
                <th className="py-2.5 px-3">P95 Latency</th>
                <th className="py-2.5 px-3">Cost / 1k</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {metrics.map((r) => (
                <tr key={r.retrieval_mode} className="hover:bg-slate-850/60 transition">
                  <td className="py-3 px-3 font-medium text-white">{getModeTitle(r.retrieval_mode)}</td>
                  <td className="py-3 px-3 text-emerald-400 font-bold">{(r.recall_at_5 * 100).toFixed(1)}%</td>
                  <td className="py-3 px-3">{r.mrr_at_5.toFixed(3)}</td>
                  <td className="py-3 px-3 text-emerald-400">{(r.refusal_accuracy * 100).toFixed(1)}%</td>
                  <td className="py-3 px-3">{r.p50_latency_ms.toFixed(1)}ms</td>
                  <td className="py-3 px-3 text-slate-400">{r.p95_latency_ms.toFixed(1)}ms</td>
                  <td className="py-3 px-3 text-emerald-400">${r.cost_per_1k_queries_usd.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
