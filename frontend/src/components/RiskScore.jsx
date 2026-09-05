import React, { useEffect, useRef } from 'react';
import { animateRiskScore, animateRiskGauge } from '../utils/animations';

const ARC_PATH = 'M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831';
const TICK_COUNT = 28;

const colorMap = {
  LOW: {
    stroke: '#10b981',
    glow: 'drop-shadow(0 0 16px rgba(16,185,129,0.45))',
    text: 'text-emerald-400',
    border: 'border-emerald-500/30',
    bg: 'from-emerald-950/20 via-[#0a0f1f] to-[#070b18]',
    tag: 'NOMINAL RISK',
    badgeBg: 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30',
  },
  MEDIUM: {
    stroke: '#f59e0b',
    glow: 'drop-shadow(0 0 16px rgba(245,158,11,0.45))',
    text: 'text-amber-400',
    border: 'border-amber-500/30',
    bg: 'from-amber-950/20 via-[#0a0f1f] to-[#070b18]',
    tag: 'ELEVATED SUSPICION',
    badgeBg: 'bg-amber-500/10 text-amber-300 border-amber-500/30',
  },
  HIGH: {
    stroke: '#f43f5e',
    glow: 'drop-shadow(0 0 20px rgba(244,63,94,0.55))',
    text: 'text-rose-400',
    border: 'border-rose-500/40',
    bg: 'from-rose-950/25 via-[#0a0f1f] to-[#070b18]',
    tag: 'HIGH RISK THREAT',
    badgeBg: 'bg-rose-500/15 text-rose-300 border-rose-500/40',
  },
};

function TickMarks({ color }) {
  const ticks = [];
  for (let i = 0; i <= TICK_COUNT; i++) {
    const angle = (i / TICK_COUNT) * 360 - 90;
    const rad = (angle * Math.PI) / 180;
    const inner = i % 4 === 0 ? 14.8 : 15.4;
    const outer = 16.2;
    const x1 = 18 + inner * Math.cos(rad);
    const y1 = 18 + inner * Math.sin(rad);
    const x2 = 18 + outer * Math.cos(rad);
    const y2 = 18 + outer * Math.sin(rad);
    ticks.push(
      <line
        key={i}
        x1={x1}
        y1={y1}
        x2={x2}
        y2={y2}
        stroke={color}
        strokeWidth={i % 4 === 0 ? 0.4 : 0.2}
        opacity={i % 4 === 0 ? 0.75 : 0.3}
      />
    );
  }
  return <g>{ticks}</g>;
}

export default function RiskScore({ riskScore, riskLevel = 'LOW', action, modelProbability, confidence, isStandby = false, evidence }) {
  const scoreRef = useRef(null);
  const arcRef = useRef(null);

  const safeScore = typeof riskScore === 'number' ? Math.max(0, Math.min(100, Math.round(riskScore))) : 0;
  const colors = colorMap[riskLevel] || colorMap.LOW;

  // Helper to format key/value similar to EvidencePanel
  const formatKey = (key) => key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  const formatValue = (val) => {
    if (typeof val === 'boolean') return val ? 'TRUE' : 'FALSE';
    if (typeof val === 'number') {
      if (Number.isInteger(val)) return val.toLocaleString();
      return val.toFixed(4);
    }
    return String(val);
  };

  // Deterministic mapping of high‑signal evidence fields
  const candidateDrivers = [
    { key: 'model_probability', label: 'Model Probability', format: (v) => `${(v * 100).toFixed(1)}%` },
    { key: 'amount_to_avg_ratio', label: 'Amount / Avg', format: (v) => `${v.toLocaleString(undefined, {maximumFractionDigits:2})}×` },
    { key: 'beneficiary_inflow_24h', label: 'Beneficiary Inflow (24h)', format: (v) => `₹${v.toLocaleString()}` },
    { key: 'account_age_days', label: 'Account Age', format: (v) => `${v} days` },
    { key: 'is_night', label: 'Night Transaction', format: (v) => v ? 'Yes' : 'No' },
    { key: 'is_p2p', label: 'P2P Transaction', format: (v) => v ? 'Yes' : 'No' },
  ];
  const driverItems = [];
  for (const {key, label, format} of candidateDrivers) {
    if (evidence && evidence[key] !== undefined && evidence[key] !== null && evidence[key] !== 0) {
      driverItems.push([label, format(evidence[key])]);
      if (driverItems.length >= 4) break;
    }
  }

  useEffect(() => {
    if (!isStandby && riskScore != null) {
      animateRiskScore(scoreRef.current, safeScore);
      animateRiskGauge(arcRef.current, safeScore);
    }
  }, [riskScore, safeScore, isStandby]);

  return (
    <div
      className={`
          relative flex flex-col justify-between p-4 sm:p-5 rounded-2xl border ${colors.border} bg-gradient-to-b ${colors.bg} backdrop-blur-xl shadow-lg overflow-hidden transition-all duration-300
      `}
    >
      {/* Top Card Header */}
      <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(6,182,212,0.8)]" />
          <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
            Risk Overview
          </h3>
        </div>
        <span className={`px-2.5 py-0.5 rounded-full border text-[9px] font-mono font-bold tracking-wider ${colors.badgeBg}`}>
          {isStandby ? 'STANDBY' : colors.tag}
        </span>
      </div>

      {/* Center Circular Dial Gauge */}
      <div className="relative w-44 h-44 sm:w-48 sm:h-48 mx-auto my-3 flex items-center justify-center">
        <svg viewBox="0 0 36 36" className="w-full h-full -rotate-90" style={{ filter: isStandby ? undefined : colors.glow }} aria-hidden="true">
          <TickMarks color="#334155" />
          <path d={ARC_PATH} fill="none" stroke="#080d1a" strokeWidth="2.8" />
          <path d={ARC_PATH} fill="none" stroke="#1e293b" strokeWidth="2" opacity="0.4" />
          <path
            ref={arcRef}
            d={ARC_PATH}
            fill="none"
            stroke={isStandby ? '#334155' : colors.stroke}
            strokeWidth="2.4"
            strokeDasharray={isStandby ? '0, 100' : '0, 100'}
            strokeLinecap="round"
          />
        </svg>

        {/* Dial Center Content */}
        <div className="absolute inset-0 flex flex-col items-center justify-center rotate-0">
          <div className="flex items-baseline">
            <span ref={scoreRef} className={`text-4xl sm:text-5xl font-black font-mono tabular-nums ${isStandby ? 'text-gray-500' : colors.text}`}>
              {isStandby ? '00' : safeScore}
            </span>
            <span className="text-xs font-mono text-gray-500 ml-1">/100</span>
          </div>
          <span className="text-[9px] uppercase tracking-[0.22em] font-black text-gray-300 mt-0.5">
            {isStandby ? 'READY TO SCORE' : 'CALIBRATED RISK'}
          </span>
          <span className="text-[8px] uppercase tracking-[0.2em] font-mono text-cyan-400/80">
            DETERMINISTIC
          </span>
        </div>
      </div>
      <p className="sr-only">Sentinel Risk Score</p>

      {/* Risk Drivers Section */}
      {driverItems.length > 0 ? (
        <div className="mt-4 space-y-2">
          <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 mb-1">Risk Drivers</h4>
          {driverItems.map(([key, val]) => (
            <div key={key} className="flex justify-between items-center text-xs text-gray-300 font-mono p-2 rounded-lg bg-slate-950/70 border border-indigo-500/20 hover:border-cyan-400/30 transition-colors">
              <span className="font-medium text-gray-200">{formatKey(key)}</span>
              <span className="text-gray-400">{formatValue(val)}</span>
            </div>
          ))}
        </div>
      ) : (
        <div className="mt-4 text-xs text-gray-500 italic">No additional drivers returned</div>
      )}

      {/* Bottom Summary Indicators */}
      <div className="pt-3 border-t border-indigo-500/15 grid grid-cols-2 gap-2 text-center font-mono">
        <div className="p-2 rounded-lg bg-slate-950/70 border border-indigo-500/15">
          <div className="text-[8.5px] uppercase tracking-wider text-gray-400 font-semibold">RISK LEVEL</div>
          <div className={`text-xs font-black tracking-wider mt-0.5 ${isStandby ? 'text-gray-500' : colors.text}`}>
            {isStandby ? '—' : riskLevel}
          </div>
        </div>
        <div className="p-2 rounded-lg bg-slate-950/70 border border-indigo-500/15">
          <div className="text-[8.5px] uppercase tracking-wider text-gray-400 font-semibold">ACTION</div>
          <div className={`text-xs font-black tracking-wider mt-0.5 ${isStandby ? 'text-gray-500' : action === 'HOLD' ? 'text-rose-400' : action === 'REVIEW' ? 'text-amber-400' : 'text-emerald-400'}`}>
            {isStandby ? '—' : (action || 'ALLOW')}
          </div>
        </div>
      </div>
    </div>
  );
}
