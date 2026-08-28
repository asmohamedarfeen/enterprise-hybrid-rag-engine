import React from 'react';
import { useWorkspace } from '../context/WorkspaceContext';
import { Shield, Building2, UserCircle, CheckCircle2 } from 'lucide-react';

export const Header: React.FC = () => {
  const { currentTenant, setCurrentTenant, availableTenants, currentRole, setCurrentRole } = useWorkspace();

  const roles = [
    { id: 'admin', label: 'Admin', color: 'bg-rose-500/10 text-rose-400 border-rose-500/30' },
    { id: 'engineering', label: 'Engineering', color: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' },
    { id: 'finance', label: 'Finance', color: 'bg-amber-500/10 text-amber-400 border-amber-500/30' },
    { id: 'hr', label: 'HR', color: 'bg-sky-500/10 text-sky-400 border-sky-500/30' },
  ];

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur px-6 flex items-center justify-between sticky top-0 z-30">
      <div className="flex items-center space-x-3">
        <div className="w-9 h-9 rounded-lg bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 font-bold">
          <Shield className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-sm font-semibold text-white tracking-wide flex items-center gap-2">
            Enterprise Hybrid RAG
            <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-mono">
              v1.0
            </span>
          </h1>
          <p className="text-xs text-slate-400">Multi-Tenant Document Intelligence Engine</p>
        </div>
      </div>

      <div className="flex items-center space-x-6">
        {/* Tenant Switcher */}
        <div className="flex items-center space-x-2 bg-slate-850 px-3 py-1.5 rounded-lg border border-slate-700/60 text-xs">
          <Building2 className="w-4 h-4 text-emerald-400" />
          <span className="text-slate-400">Tenant:</span>
          <select
            value={currentTenant.id}
            onChange={(e) => {
              const selected = availableTenants.find((t) => t.id === e.target.value);
              if (selected) setCurrentTenant(selected);
            }}
            className="bg-transparent text-white font-medium focus:outline-none cursor-pointer"
          >
            {availableTenants.map((t) => (
              <option key={t.id} value={t.id} className="bg-slate-900 text-white">
                {t.name}
              </option>
            ))}
          </select>
        </div>

        {/* RBAC Role Switcher */}
        <div className="flex items-center space-x-2 bg-slate-850 px-3 py-1.5 rounded-lg border border-slate-700/60 text-xs">
          <UserCircle className="w-4 h-4 text-slate-400" />
          <span className="text-slate-400">RBAC Role:</span>
          <div className="flex space-x-1">
            {roles.map((r) => (
              <button
                key={r.id}
                onClick={() => setCurrentRole(r.id as any)}
                className={`px-2 py-0.5 rounded border text-[11px] transition font-medium ${
                  currentRole === r.id
                    ? `${r.color} font-semibold shadow-sm`
                    : 'bg-transparent text-slate-400 border-transparent hover:text-slate-200'
                }`}
              >
                {r.label}
              </button>
            ))}
          </div>
        </div>

        {/* Status indicator */}
        <div className="hidden lg:flex items-center gap-1.5 text-xs text-emerald-400 bg-emerald-500/10 px-2.5 py-1 rounded-full border border-emerald-500/20">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
          Engine Online
        </div>
      </div>
    </header>
  );
};
