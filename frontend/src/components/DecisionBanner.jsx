// src/components/DecisionBanner.jsx
import React from 'react';

export default function DecisionBanner({ riskLevel, action }) {
  const levelStyles = {
    LOW: 'bg-emerald-950/70 border-emerald-500/50 text-emerald-400',
    MEDIUM: 'bg-amber-950/70 border-amber-500/50 text-amber-400',
    HIGH: 'bg-rose-950/70 border-rose-500/50 text-rose-400',
  };
  const actionStyles = {
    ALLOW: 'bg-emerald-900/50 border-emerald-400/60 text-emerald-300',
    REVIEW: 'bg-amber-900/50 border-amber-400/60 text-amber-300',
    HOLD: 'bg-rose-900/50 border-rose-400/60 text-rose-300',
  };

  const levelClass = levelStyles[riskLevel] || 'bg-gray-900/70 border-gray-600 text-gray-300';
  const actionClass = actionStyles[action] || 'bg-gray-900/70 border-gray-600 text-gray-300';

  return (
    <div className="flex flex-wrap gap-3">
      <span className={`px-3.5 py-1.5 rounded-lg border text-sm font-semibold tracking-wide flex items-center gap-2 ${levelClass}`}>
        <span className="w-2 h-2 rounded-full bg-current"></span>
        Risk Level: {riskLevel}
      </span>
      <span className={`px-3.5 py-1.5 rounded-lg border text-sm font-bold tracking-wide flex items-center gap-2 ${actionClass}`}>
        <span className="w-2 h-2 rounded-full bg-current"></span>
        Action: {action}
      </span>
    </div>
  );
}

