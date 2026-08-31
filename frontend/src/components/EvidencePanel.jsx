// src/components/EvidencePanel.jsx
import React from 'react';

export default function EvidencePanel({ evidence }) {
  if (!evidence) return null;
  return (
    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700/40">
      <h3 className="text-xs uppercase tracking-wider font-semibold text-gray-400 mb-2">Network & Behavioral Evidence</h3>
      <pre className="bg-gray-950/80 p-3 rounded-md overflow-x-auto text-xs font-mono text-emerald-400 border border-gray-800">
        {JSON.stringify(evidence, null, 2)}
      </pre>
    </div>
  );
}

