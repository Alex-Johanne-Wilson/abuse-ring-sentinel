// src/components/SystemStatus.jsx
import React, { useEffect, useState } from 'react';
import { getHealth, getModelInfo } from '../services/api';
import { animateStatusIndicator } from '../utils/animations';

export default function SystemStatus() {
  const [health, setHealth] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [error, setError] = useState(null);
  const [latency, setLatency] = useState(null);

  useEffect(() => {
    const start = performance.now();
    getHealth()
      .then(() => {
        const end = performance.now();
        setLatency(Math.round(end - start));
        setHealth('ok');
      })
      .catch((err) => {
        if (err.response && err.response.status === 503) {
          setHealth('unavailable');
        } else {
          setHealth('error');
          setError(err.message);
        }
      });
    getModelInfo()
      .then((res) => setModelInfo(res.data))
      .catch((err) => {
        setError(err.message);
      });
  }, []);

  // Trigger subtle pulse for connected status
  useEffect(() => {
    if (health === 'ok') {
      animateStatusIndicator();
    }
  }, [health]);

  return (
    <div className="bg-gray-800/70 backdrop-blur rounded p-4 mb-4 text-gray-100">
      <h2 className="text-lg font-semibold mb-2">System Status</h2>
      {error && <div className="text-red-400">Error: {error}</div>}
      <ul className="list-disc list-inside space-y-1">
        <li>
          API: {health === null ? 'Loading...' : health === 'ok' ? <span className="text-green-400">Connected</span> : health === 'unavailable' ? <span className="text-yellow-400">Unavailable</span> : <span className="text-red-400">Error</span>}
        </li>
        {modelInfo && (
          <>
            <li>Model: {modelInfo.model}</li>
            <li>Engine Version: {modelInfo.engine_version}</li>
            <li>Feature Count: {modelInfo.features}</li>
          </>
        )}
        {latency !== null && <li>Health Check Latency: {latency} ms</li>}
      </ul>
    </div>
  );
}
