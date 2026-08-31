// src/components/RiskScore.jsx
import React, { useEffect, useRef } from 'react';
import { animateRiskScore } from '../utils/animations';

export default function RiskScore({ riskScore, riskLevel }) {
  const scoreRef = useRef(null);

  useEffect(() => {
    if (riskScore != null && scoreRef.current) {
      animateRiskScore(scoreRef.current, riskScore);
    }
  }, [riskScore]);

  const levelStyles = {
    LOW: {
      bg: 'bg-emerald-950/40 border-emerald-500/30 text-emerald-400',
      stroke: 'text-emerald-400',
    },
    MEDIUM: {
      bg: 'bg-amber-950/40 border-amber-500/30 text-amber-400',
      stroke: 'text-amber-400',
    },
    HIGH: {
      bg: 'bg-rose-950/40 border-rose-500/30 text-rose-400',
      stroke: 'text-rose-400',
    },
  }[riskLevel] || {
    bg: 'bg-gray-900/60 border-gray-700/50 text-gray-300',
    stroke: 'text-indigo-400',
  };

  const safeScore = typeof riskScore === 'number' ? Math.max(0, Math.min(100, riskScore)) : 0;

  return (
    <div className={`flex flex-col items-center justify-center p-5 rounded-lg border ${levelStyles.bg} shadow-inner`}> 
      <div className="relative w-28 h-28">
        <svg viewBox="0 0 36 36" className="w-full h-full -rotate-90">
          <path
            className="text-gray-800 stroke-current"
            strokeWidth="3.5"
            fill="none"
            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
          />
          <path
            className={`${levelStyles.stroke} stroke-current transition-all duration-700 ease-out`}
            strokeWidth="3.5"
            strokeDasharray={`${safeScore}, 100`}
            strokeLinecap="round"
            fill="none"
            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
          />
        </svg>
        <div className="flex items-center justify-center absolute inset-0 text-3xl font-extrabold font-mono" ref={scoreRef}>
          {safeScore}
        </div>
      </div>
      <div className="mt-3 text-xs uppercase tracking-widest font-bold opacity-80">Sentinel Risk Score</div>
    </div>
  );
}

