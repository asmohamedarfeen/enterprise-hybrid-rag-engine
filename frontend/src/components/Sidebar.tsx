import React from 'react';
import { MessageSquareText, Files, BarChart3, Lock, Cpu } from 'lucide-react';

interface SidebarProps {
  activeTab: 'chat' | 'documents' | 'evals';
  setActiveTab: (tab: 'chat' | 'documents' | 'evals') => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, setActiveTab }) => {
  const navItems = [
    { id: 'chat', label: 'Split-Screen Chat', icon: MessageSquareText, desc: 'Query with citations' },
    { id: 'documents', label: 'Document Manager', icon: Files, desc: 'Upload & chunk inspector' },
    { id: 'evals', label: 'Evaluation Metrics', icon: BarChart3, desc: '4-Mode benchmark suite' },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-900/50 flex flex-col justify-between p-4">
      <div className="space-y-6">
        <div>
          <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider px-3 mb-2">
            Navigation
          </p>
          <nav className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id as any)}
                  className={`w-full flex items-start gap-3 px-3 py-2.5 rounded-lg text-left transition ${
                    isActive
                      ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shadow-sm'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60 border border-transparent'
                  }`}
                >
                  <Icon className={`w-5 h-5 mt-0.5 ${isActive ? 'text-emerald-400' : 'text-slate-400'}`} />
                  <div>
                    <div className="text-sm font-medium">{item.label}</div>
                    <div className="text-[11px] text-slate-500">{item.desc}</div>
                  </div>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Architecture Highlights Pill */}
        <div className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2.5">
          <div className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
            <Cpu className="w-3.5 h-3.5 text-emerald-400" />
            Engine Core Architecture
          </div>
          <div className="space-y-1.5 text-[11px] text-slate-400 font-mono">
            <div className="flex justify-between">
              <span>Embedding:</span>
              <span className="text-slate-300">all-MiniLM-L6 (384d)</span>
            </div>
            <div className="flex justify-between">
              <span>Lexical:</span>
              <span className="text-slate-300">BM25 / tsvector</span>
            </div>
            <div className="flex justify-between">
              <span>Fusion:</span>
              <span className="text-slate-300">RRF (k=60)</span>
            </div>
            <div className="flex justify-between">
              <span>Reranker:</span>
              <span className="text-slate-300">Cross-Encoder Top-5</span>
            </div>
          </div>
        </div>
      </div>

      <div className="p-3 rounded-lg bg-emerald-950/20 border border-emerald-800/30 text-[11px] text-emerald-400 flex items-center gap-2">
        <Lock className="w-4 h-4 shrink-0" />
        <span>Pre-filtered Row-Level Security Enforced</span>
      </div>
    </aside>
  );
};
