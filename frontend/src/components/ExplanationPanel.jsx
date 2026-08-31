// src/components/ExplanationPanel.jsx
import React from 'react';

export default function ExplanationPanel({ explanation }) {
  if (!explanation) return null;
  return (
    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700/40">
      <h3 className="text-xs uppercase tracking-wider font-semibold text-gray-400 mb-2">AI Sentinel Investigation Summary</h3>
      <div className="bg-gray-950/80 p-3.5 rounded-md text-sm text-gray-200 border border-gray-800 leading-relaxed font-sans">
        {typeof explanation === 'object' ? (
          <pre className="text-xs font-mono text-indigo-300 overflow-x-auto">
            {JSON.stringify(explanation, null, 2)}
          </pre>
        ) : (
          <p>{explanation}</p>
        )}
      </div>
    </div>
  );
}

