// src/components/AuditPanel.jsx
import React, { useState } from 'react';

export default function AuditPanel({ data }) {
  const [open, setOpen] = useState(false);
  if (!data) return null;

  return (
    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700/40">
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center justify-between w-full text-xs uppercase tracking-wider font-semibold text-gray-400 hover:text-gray-200 transition-colors"
      >
        <span>Raw Decision Payload (Audit Log)</span>
        <span>{open ? '▲ Collapse' : '▼ Expand'}</span>
      </button>
      {open && (
        <pre className="mt-3 bg-gray-950/90 p-3.5 rounded-md overflow-x-auto text-xs font-mono text-gray-300 border border-gray-800 max-h-64 overflow-y-auto">
          {JSON.stringify(data, null, 2)}
        </pre>
      )}
    </div>
  );
}

