import React, { useEffect, useRef } from 'react';
import { animateEvidenceStagger } from '../utils/animations';

function parseSignal(signal) {
  const colonIdx = signal.indexOf(':');
  if (colonIdx > 0 && colonIdx < 50) {
    return {
      category: inferCategory(signal),
      title: signal.slice(0, colonIdx).trim(),
      value: signal.slice(colonIdx + 1).trim(),
    };
  }
  return {
    category: inferCategory(signal),
    title: signal.split(' ').slice(0, 3).join(' '),
    value: signal,
  };
}

function inferCategory(text) {
  const t = text.toLowerCase();
  if (t.includes('device') || t.includes('infrastructure')) return 'DEVICE';
  if (t.includes('ip') || t.includes('subnet') || t.includes('proxy')) return 'IP_CLUSTER';
  if (t.includes('beneficiary') || t.includes('funnel') || t.includes('mule')) return 'BENEFICIARY';
  if (t.includes('velocity') || t.includes('amount') || t.includes('burst')) return 'VELOCITY';
  if (t.includes('neighbor') || t.includes('peer') || t.includes('collusion')) return 'TOPOLOGY';
  return 'NETWORK';
}

function inferSeverity(text) {
  const t = text.toLowerCase();
  if (t.includes('high') || t.includes('burst') || t.includes('anomaly') || t.includes('collusion') || t.includes('ring')) {
    return { label: 'CRITICAL', color: 'text-rose-400 border-rose-500/30 bg-rose-500/10' };
  }
  if (t.includes('elevated') || t.includes('shared') || t.includes('multiple') || t.includes('velocity')) {
    return { label: 'ELEVATED', color: 'text-amber-400 border-amber-500/30 bg-amber-500/10' };
  }
  return { label: 'SIGNAL', color: 'text-cyan-400 border-cyan-500/30 bg-cyan-500/10' };
}

export default function NetworkSignals({ signals }) {
  const gridRef = useRef(null);

  useEffect(() => {
    if (gridRef.current) {
      animateEvidenceStagger(Array.from(gridRef.current.querySelectorAll('.signal-item')));
    }
  }, [signals]);

  if (!signals?.length) return null;

  return (
    <div className="relative h-full flex flex-col justify-between p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Top Header */}
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15 mb-4">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-violet-400 shadow-[0_0_8px_rgba(167,139,250,0.8)]" />
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
              Network Risk Signals
            </h3>
          </div>
          <span className="text-[9px] font-mono text-cyan-400 uppercase tracking-wider">
            {signals.length} ACTIVE SIGNALS
          </span>
        </div>

        {/* Signals List */}
        <div ref={gridRef} className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
          {signals.map((sig, idx) => {
            const { category, title, value } = parseSignal(sig);
            const severity = inferSeverity(sig);

            return (
              <div
                key={idx}
                className="signal-item p-3 rounded-xl border border-indigo-500/20 bg-slate-950/70 hover:border-cyan-400/40 transition-all duration-200"
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="text-[9px] font-mono text-cyan-400 font-bold tracking-wider mr-1">[{category}]</span>
                  <span className={`text-[8px] font-mono font-bold px-1.5 py-0.5 rounded border ${severity.color}`}>
                    {severity.label}
                  </span>
                </div>
                <div className="text-xs font-bold text-gray-200 font-mono">
                  {title}
                </div>
                <div className="text-[11px] text-gray-400 font-mono mt-0.5 break-words">
                  {value}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Bottom Telemetry Note */}
      <div className="pt-3 border-t border-indigo-500/15 flex items-center justify-between text-[9px] font-mono text-gray-500">
        <span>CORRELATED TOPOLOGY</span>
        <span>STREAMING EVALUATION</span>
      </div>
    </div>
  );
}
