import React, { useState, useEffect, useRef } from 'react';
import { animateEvidenceStagger } from '../utils/animations';

const CATEGORIES = {
  Transaction: ['amount', 'amount_to_avg_ratio', 'is_p2p'],
  Behavioral: ['device_unique_users', 'device_velocity_1h', 'user_prior_risk', 'shared_infra_ratio'],
  Temporal: ['is_night', 'cluster_velocity_15m'],
  Network: [
    'ip_unique_users', 'ip_velocity_1h', 'direct_peers_count',
    'two_hop_users_count', 'neighbor_max_prior_risk',
    'beneficiary_inflow_24h', 'beneficiary_unique_payers_24h',
  ],
  'Risk Context': ['model_probability', 'account_age_days'],
};

function formatKey(key) {
  return key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

function formatValue(val) {
  if (typeof val === 'boolean') return val ? 'TRUE' : 'FALSE';
  if (typeof val === 'number') {
    if (Number.isInteger(val)) return val.toLocaleString();
    return val.toFixed(4);
  }
  return String(val);
}

function CategorySection({ title, items, defaultOpen }) {
  const [open, setOpen] = useState(defaultOpen);
  const cardsRef = useRef(null);

  useEffect(() => {
    if (open && cardsRef.current) {
      const cards = cardsRef.current.querySelectorAll('.evidence-metric-card');
      animateEvidenceStagger(Array.from(cards));
    }
  }, [open, items]);

  if (!items.length) return null;

  return (
    <div className="border border-indigo-500/15 rounded-xl overflow-hidden bg-slate-950/60 shadow-sm">
      <button
        type="button"
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-3.5 py-2.5 bg-slate-900/80 hover:bg-slate-800/80 transition-colors text-left"
      >
        <span className="text-[10px] uppercase tracking-wider font-bold text-gray-300 flex items-center gap-2 font-mono">
          <span className="w-1.5 h-1.5 rounded-full bg-cyan-400" />
          {title}
          <span className="text-cyan-400/80 text-[9px]">[{items.length} SIGNALS]</span>
        </span>
        <span className="text-gray-400 text-xs font-mono">{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div ref={cardsRef} className="p-2.5 grid grid-cols-1 sm:grid-cols-2 gap-2 bg-[#050b1a]/90">
          {items.map(([key, val]) => (
            <div
              key={key}
              className="evidence-metric-card p-2.5 rounded-lg bg-slate-950/80 border border-indigo-500/15 hover:border-cyan-400/40 transition-all duration-200"
            >
              <div className="text-[8.5px] uppercase tracking-wider text-gray-400 font-bold font-mono flex items-center justify-between">
                <span>{formatKey(key)}</span>
                <span className="text-[7.5px] text-gray-600 font-mono">SIGNAL</span>
              </div>
              <div className="text-xs font-mono text-cyan-300 font-bold mt-1 break-words">
                {formatValue(val)}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function EvidencePanel({ evidence }) {
  const [showRaw, setShowRaw] = useState(false);

  const categorized = Object.entries(CATEGORIES).map(([cat, keys]) => ({
    title: cat,
    items: evidence
      ? keys.filter((k) => evidence[k] != null).map((k) => [k, evidence[k]])
      : [],
  }));

  const uncategorized = evidence
    ? Object.entries(evidence).filter(([k]) => !Object.values(CATEGORIES).flat().includes(k))
    : [];

  return (
    <div className="relative h-full flex flex-col justify-between p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15 mb-4">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(6,182,212,0.8)]" />
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
              Forensic Evidence
            </h3>
          </div>
          <span className="text-[9px] font-mono text-gray-400 uppercase tracking-wider">
            CORRELATED SIGNALS
          </span>
        </div>
        <p className="sr-only">Network &amp; Behavioral Evidence</p>

        {evidence ? (
          <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
            {categorized.map((cat, i) => (
              <CategorySection
                key={cat.title}
                title={cat.title}
                items={cat.items}
                defaultOpen={i < 2}
              />
            ))}
            {uncategorized.length > 0 && (
              <CategorySection title="Other Signals" items={uncategorized} defaultOpen={false} />
            )}
          </div>
        ) : (
          <div className="py-8 text-center flex flex-col items-center justify-center space-y-2">
            <div className="w-10 h-10 rounded-xl bg-slate-900/80 border border-indigo-500/20 flex items-center justify-center text-gray-500">
              <svg className="w-5 h-5 text-cyan-400/60" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div className="text-xs font-mono text-gray-300 font-bold">AWAITING TRANSACTION</div>
            <p className="text-[10px] text-gray-500 max-w-xs font-mono">
              Execute transaction analysis to extract 55 streaming topological &amp; behavioral signals.
            </p>
          </div>
        )}
      </div>

      {evidence && (
        <div className="pt-3 border-t border-indigo-500/15 flex flex-col space-y-2">
          <button
            type="button"
            onClick={() => setShowRaw(!showRaw)}
            className="text-[9.5px] uppercase tracking-wider font-bold text-cyan-400 hover:text-cyan-300 transition-colors flex items-center justify-between font-mono"
          >
            <span>{showRaw ? '▲ HIDE RAW EVIDENCE JSON' : '▼ VIEW RAW EVIDENCE JSON'}</span>
            <span className="text-[8px] text-gray-600 font-mono">STRUCTURED</span>
          </button>
          {showRaw && (
            <pre className="bg-[#030712] p-3 rounded-lg overflow-x-auto text-[11px] font-mono text-emerald-400 border border-indigo-500/20 max-h-48 overflow-y-auto break-words max-w-full">
              {JSON.stringify(evidence, null, 2)}
            </pre>
          )}
        </div>
      )}
    </div>
  );
}
