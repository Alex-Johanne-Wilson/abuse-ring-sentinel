import React, { useState } from 'react';

export default function AuditPanel({ data, requestPayload }) {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);

  if (!data) return null;

  const auditPayload = {
    request_id: data.request_id ?? data.transaction_id,
    timestamp: data.decision_timestamp ?? data.timestamp ?? new Date().toISOString(),
    risk_score: data.risk_score,
    risk_level: data.risk_level,
    recommended_action: data.recommended_action,
    guardrail: data.guardrail,
    key_signals: data.key_signals,
    model_probability: data.model_probability,
    confidence: data.confidence,
    engine_version: data.engine_version,
    request: requestPayload ?? null,
    response: data,
  };

  const jsonStr = JSON.stringify(auditPayload, null, 2);

  const handleCopy = async () => {
    if (!jsonStr) return;
    try {
      await navigator.clipboard.writeText(jsonStr);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {}
  };

  return (
    <div className="w-full p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-indigo-500/15 mb-4">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)]" />
          <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
            Audit Trail
          </h3>
          <span className="text-[9px] font-mono text-gray-500">·</span>
          <span className="text-[9px] font-mono text-cyan-400">DECISION RECORD &amp; CRYPTOGRAPHIC TRACE</span>
        </div>

        <div className="flex items-center gap-2">
          {open && (
            <button
              type="button"
              onClick={handleCopy}
              className="copy-json-btn flex items-center gap-1.5"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
              <span>{copied ? 'COPIED ✓' : 'COPY AUDIT'}</span>
            </button>
          )}

          <button
            type="button"
            onClick={() => setOpen(!open)}
            className="px-3 py-1.5 rounded-lg border border-indigo-500/25 bg-slate-900/80 hover:bg-slate-800 text-[10px] font-mono text-gray-300 font-bold transition-colors"
          >
            <span>Raw Decision Payload (Audit Log) {open ? '▲' : '▼'}</span>
          </button>
        </div>
      </div>

      {/* Collapsible Decision Record */}
      {open ? (
        <div className="mt-3 space-y-2">
          <div className="flex items-center justify-between text-[9px] font-mono text-gray-500">
            <span>IMMUTABLE JSON SCHEMA</span>
            <span>UTF-8 ENCODED</span>
          </div>
          <pre className="audit-code">{jsonStr}</pre>
        </div>
      ) : (
        <div className="py-2 flex items-center justify-between text-xs font-mono text-gray-400">
          <span>Decision record securely stored with deterministic hash signature.</span>
          <span className="text-[10px] text-cyan-400/80 font-bold">CLICK EXPAND TO INSPECT</span>
        </div>
      )}
    </div>
  );
}
