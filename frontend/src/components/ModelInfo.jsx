// src/components/ModelInfo.jsx
import React, { useEffect, useState } from 'react';
import { getModelInfo } from '../services/api';

export default function ModelInfo() {
  const [info, setInfo] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getModelInfo()
      .then((res) => setInfo(res.data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) {
    return <div className="text-red-600">Model info error: {error}</div>;
  }
  if (!info) {
    return <div className="text-gray-600">Loading model info…</div>;
  }
  return (
    <div className="bg-white shadow rounded p-4 mb-4">
      <h2 className="text-lg font-semibold mb-2">Model Info</h2>
      <ul className="list-disc list-inside">
        <li><strong>Model:</strong> {info.model}</li>
        <li><strong>Engine Version:</strong> {info.engine_version}</li>
        <li><strong>Feature Count:</strong> {info.features}</li>
      </ul>
    </div>
  );
}
