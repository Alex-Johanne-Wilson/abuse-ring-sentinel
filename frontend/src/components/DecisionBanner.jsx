import React from 'react';

const ACTION_CONFIG = {
  ALLOW: {
    badge: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    desc: 'Transaction verified nominal. Low risk of abuse-ring affiliation.',
    iconColor: '#10b981',
  },
  REVIEW: {
    badge: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    desc: 'Elevated topological velocity signals. Flagged for secondary human verification.',
    iconColor: '#f59e0b',
  },
  HOLD: {
    badge: 'bg-rose-500/20 text-rose-400 border-rose-500/40',
    desc: 'Critical coordinated abuse pattern detected. Immediate payment interception.',
    iconColor: '#f43f5e',
  },
};

const RISK_LEVEL_CONFIG = {
  LOW: {
    badge: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    threat: 'NOMINAL RISK',
    border: 'border-emerald-500/30',
    bg: 'from-emerald-950/40 to-slate-950/60',
    indicator: 'bg-emerald-400',
  },
  MEDIUM: {
    badge: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    threat: 'ELEVATED SUSPICION',
    border: 'border-amber-500/30',
    bg: 'from-amber-950/40 to-slate-950/60',
    indicator: 'bg-amber-400',
  },
  HIGH: {
    badge: 'bg-rose-500/20 text-rose-400 border-rose-500/40',
    threat: 'HIGH RISK THREAT',
    border: 'border-rose-500/40',
    bg: 'from-rose-950/50 to-slate-950/60',
    indicator: 'bg-rose-400',
  },
};

export default function DecisionBanner({ riskLevel = 'LOW', action = 'ALLOW' }) {
  const risk = RISK_LEVEL_CONFIG[riskLevel] || RISK_LEVEL_CONFIG.LOW;
  const act = ACTION_CONFIG[action] || ACTION_CONFIG.ALLOW;

  return (
    <div
      role="region"
      aria-label={`Risk Level: ${riskLevel}, Action: ${action}`}
      className={`
        w-full p-4 rounded-xl border ${risk.border} bg-gradient-to-r ${risk.bg}
        backdrop-blur-md shadow-md flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3
      `}
    >
      <div className="flex items-center gap-3">
        <span
          className={`w-3 h-3 rounded-full ${risk.indicator} animate-pulse-soft shadow-[0_0_10px_currentColor]`}
        />
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-black uppercase tracking-wider text-gray-100 font-mono">
              THREAT EVALUATION:
            </span>
            <span className={`text-xs font-black px-2 py-0.5 rounded border font-mono ${risk.badge}`}>
              {riskLevel}
            </span>
            <span className="text-gray-500 text-xs font-mono">/</span>
            <span className={`text-xs font-black px-2 py-0.5 rounded border font-mono ${act.badge}`}>
              {action}
            </span>
          </div>
          <p className="text-[11px] text-gray-300 mt-1 font-mono">{act.desc}</p>
        </div>
      </div>

      <div className="flex items-center gap-2 self-end sm:self-auto text-[9px] font-mono">
        <span className="px-2 py-1 rounded bg-slate-900/80 border border-indigo-500/20 text-gray-400">
          AUTOMATED DECISION
        </span>
      </div>
    </div>
  );
}
