// src/components/ResultPanel.jsx
import React, { useEffect, useRef } from 'react';
import DecisionBanner from './DecisionBanner';
import EvidencePanel from './EvidencePanel';
import NetworkSignals from './NetworkSignals';
import ExplanationPanel from './ExplanationPanel';
import AuditPanel from './AuditPanel';
import RiskScore from './RiskScore';
import NetworkVisualization from './NetworkVisualization';
import { animatePanelIn } from '../utils/animations';

export default function ResultPanel({ result }) {
  const panelRef = useRef(null);

  useEffect(() => {
    if (panelRef.current) {
      animatePanelIn(panelRef.current);
    }
  }, [result]);

  if (!result) return null;
  const {
    transaction_id,
    risk_score,
    risk_level,
    recommended_action,
    model_probability,
    confidence,
    key_signals,
    evidence,
    guardrail,
    explanation,
    engine_version,
    summary,
  } = result;

  return (
    <div ref={panelRef} className="bg-gray-800/80 backdrop-blur rounded-xl border border-gray-700/60 p-6 shadow-xl space-y-5">
      <div className="flex items-center justify-between border-b border-gray-700/60 pb-3">
        <h2 className="text-xl font-bold text-gray-100 flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-indigo-400"></span>
          Risk Assessment Decision
        </h2>
        {engine_version && (
          <span className="text-xs font-mono text-gray-400 bg-gray-900/60 px-2.5 py-1 rounded">
            Engine {engine_version}
          </span>
        )}
      </div>

      <DecisionBanner riskLevel={risk_level} action={recommended_action} />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <RiskScore riskScore={risk_score} riskLevel={risk_level} />
        <div className="bg-gray-900/60 p-4 rounded-lg border border-gray-700/40 flex flex-col justify-center">
          <span className="text-xs uppercase tracking-wider text-gray-400 font-semibold mb-2">Network Topology & Signals</span>
          <NetworkVisualization evidence={evidence} />
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 bg-gray-900/40 p-4 rounded-lg border border-gray-700/30 text-sm">
        <div>
          <div className="text-xs text-gray-400 uppercase tracking-wide">Transaction ID</div>
          <div className="font-mono text-gray-200 mt-0.5 truncate" title={transaction_id}>{transaction_id}</div>
        </div>
        {model_probability !== undefined && (
          <div>
            <div className="text-xs text-gray-400 uppercase tracking-wide">Model Probability</div>
            <div className="font-semibold text-gray-200 mt-0.5">{(model_probability * 100).toFixed(1)}%</div>
          </div>
        )}
        {confidence !== undefined && (
          <div>
            <div className="text-xs text-gray-400 uppercase tracking-wide">Confidence</div>
            <div className="font-semibold text-gray-200 mt-0.5">{(confidence * 100).toFixed(1)}%</div>
          </div>
        )}
      </div>

      {key_signals && key_signals.length > 0 && (
        <NetworkSignals signals={key_signals} />
      )}
      {evidence && (
        <EvidencePanel evidence={evidence} />
      )}
      {explanation && (
        <ExplanationPanel explanation={explanation} />
      )}
      {guardrail && (
        <div className="p-3 border-l-4 border-cyan-500 bg-cyan-950/40 rounded-r-lg text-sm text-cyan-200">
          <strong className="text-cyan-400">Deterministic Guardrail:</strong> {guardrail}
        </div>
      )}
      {/* Traceability panel */}
      <AuditPanel data={result} />
    </div>
  );
}

