// src/components/NetworkSignals.jsx
import React from 'react';

export default function NetworkSignals({ signals }) {
  if (!signals || signals.length === 0) return null;
  return (
    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700/40">
      <h3 className="text-xs uppercase tracking-wider font-semibold text-gray-400 mb-2">Triggered Network Signals</h3>
      <div className="flex flex-wrap gap-2">
        {signals.map((sig, idx) => (
          <span key={idx} className="px-2.5 py-1 bg-indigo-950/80 border border-indigo-500/40 text-indigo-300 rounded text-xs font-mono">
            {sig}
          </span>
        ))}
      </div>
    </div>
  );
}

