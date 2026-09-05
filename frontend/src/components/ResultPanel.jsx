import React, { useEffect, useRef } from 'react';
import DecisionBanner from './DecisionBanner';
import EvidencePanel from './EvidencePanel';
import NetworkSignals from './NetworkSignals';
import ExplanationPanel from './ExplanationPanel';
import AuditPanel from './AuditPanel';
import RiskScore from './RiskScore';
import NetworkVisualization from './NetworkVisualization';
import { createInvestigationTimeline } from '../utils/animations';

export default function ResultPanel({ result, transaction }) {
  const completeRef = useRef(null);
  const bannerRef = useRef(null);
  const gaugeRef = useRef(null);
  const networkRef = useRef(null);
  const signalsRef = useRef(null);
  const evidenceRef = useRef(null);
  const explanationRef = useRef(null);
  const auditRef = useRef(null);
  const timelineRef = useRef(null);

  useEffect(() => {
    timelineRef.current = createInvestigationTimeline({
      complete: completeRef.current,
      banner: bannerRef.current,
      gauge: gaugeRef.current,
      network: networkRef.current,
      signals: signalsRef.current,
      evidence: evidenceRef.current,
      explanation: explanationRef.current,
      audit: auditRef.current,
    });
    return () => { try { timelineRef.current?.pause?.(); } catch {} };
  }, [result]);

  if (!result) return null;

  const {
    transaction_id, risk_score, risk_level, recommended_action,
    model_probability, confidence, key_signals, evidence,
    guardrail, explanation, engine_version,
  } = result;

  return (
    <div className="space-y-6">
      <div ref={completeRef} className="flex items-center justify-between p-3 rounded-xl border border-emerald-500/35 bg-gradient-to-r from-emerald-950/60 to-slate-950/80 shadow-[0_0_20px_rgba(16,185,129,0.2)]">
        <div className="flex items-center gap-2.5">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-soft shadow-[0_0_8px_rgba(52,211,153,0.9)]" />
          <span className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-400 font-mono">Analysis Complete</span>
        </div>
        <span className="text-[10px] text-gray-400 font-mono">INVESTIGATION RESULTS READY</span>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-bold uppercase tracking-wider text-gray-100 flex items-center gap-2 font-mono">
          <span className="w-2 h-2 rounded-full bg-indigo-400 animate-pulse-soft" />
          Risk Assessment Decision
        </h2>
        <div className="flex items-center gap-2">
          {transaction_id && (
            <span className="text-xs font-mono text-cyan-300 bg-slate-900/80 px-2.5 py-1 rounded border border-indigo-500/20 font-bold">
              {transaction_id}
            </span>
          )}
          {engine_version && (
            <span className="text-xs font-mono text-gray-400 bg-gray-900/60 px-2.5 py-1 rounded border border-gray-700/40">
              Engine {String(engine_version).startsWith('v') ? engine_version : `v${engine_version}`}
            </span>
          )}
        </div>
      </div>

      <div ref={bannerRef}>
        <DecisionBanner riskLevel={risk_level} action={recommended_action} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
        <div ref={gaugeRef} className="lg:col-span-5">
          <RiskScore
            riskScore={risk_score}
            riskLevel={risk_level}
            action={recommended_action}
            modelProbability={model_probability}
            confidence={confidence}
            evidence={evidence}
          />
        </div>
        <div ref={networkRef} className="lg:col-span-7">
          <NetworkVisualization evidence={evidence} transaction={transaction} riskLevel={risk_level} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div ref={signalsRef}>
          <NetworkSignals signals={key_signals} />
        </div>
        <div ref={evidenceRef}>
          <EvidencePanel evidence={evidence} />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5">
        <div ref={explanationRef}>
          <ExplanationPanel explanation={explanation} />
        </div>
      </div>

      {guardrail && (
        <div className="p-3.5 rounded-xl border border-cyan-500/30 bg-cyan-950/30 text-xs font-mono text-cyan-200">
          <strong className="text-cyan-400 font-bold">Deterministic Guardrail:</strong> {guardrail}
        </div>
      )}

      <div ref={auditRef}>
        <AuditPanel data={result} requestPayload={transaction} />
      </div>
    </div>
  );
}
