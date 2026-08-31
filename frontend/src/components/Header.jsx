// src/components/Header.jsx
import React, { useEffect, useState } from 'react';
import { getHealth } from '../services/api';
import { animateStatusIndicator } from '../utils/animations';

export default function Header() {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    getHealth()
      .then(() => setHealth('ok'))
      .catch(() => setHealth('error'));
  }, []);

  useEffect(() => {
    if (health === 'ok') animateStatusIndicator();
  }, [health]);

  return (
    <header className="bg-gray-900 text-white p-4 mb-4 shadow-lg flex items-center justify-between">
      <div>
        <h1 className="text-2xl font-bold">AI Risk Manager – Abuse‑Ring Sentinel</h1>
        <p className="text-sm mt-1">Network‑aware fraud‑risk intelligence dashboard</p>
      </div>
      <div className="text-sm">
        API: {health === null ? '…' : health === 'ok' ? <span className="text-green-400">Connected</span> : <span className="text-red-400">Error</span>}
      </div>
    </header>
  );
}
