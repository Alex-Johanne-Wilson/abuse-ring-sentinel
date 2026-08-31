// src/components/HealthStatus.jsx
import React, { useEffect, useState } from 'react';
import { getHealth } from '../services/api';

export default function HealthStatus() {
  const [status, setStatus] = useState('loading'); // loading | ok | unavailable | error
  const [error, setError] = useState(null);

  useEffect(() => {
    getHealth()
      .then(() => setStatus('ok'))
      .catch((err) => {
        if (err.response && err.response.status === 503) {
          setStatus('unavailable');
        } else {
          setStatus('error');
          setError(err.message);
        }
      });
  }, []);

  if (status === 'loading') {
    return <div className="text-gray-600">Checking backend…</div>;
  }
  if (status === 'ok') {
    return <div className="text-green-600 font-medium">● Backend Connected</div>;
  }
  if (status === 'unavailable') {
    return <div className="text-yellow-600 font-medium">● Backend Unavailable (missing network state)</div>;
  }
  return (
    <div className="text-red-600 font-medium">● Backend Error: {error}</div>
  );
}
