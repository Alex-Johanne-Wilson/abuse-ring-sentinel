// src/components/TransactionForm.jsx
import React, { useState, useEffect } from 'react';
import { demoTransactions } from '../data/demoTransactions';
import { scoreTransaction } from '../services/api';
import ErrorAlert from './ErrorAlert';

export default function TransactionForm({ onResult }) {
  const [selectedId, setSelectedId] = useState(demoTransactions[0].id);
  const [payload, setPayload] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load selected demo payload
  useEffect(() => {
    const demo = demoTransactions.find((d) => d.id === selectedId);
    setPayload(demo ? { ...demo.payload } : {});
  }, [selectedId]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setPayload((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res = await scoreTransaction(payload);
      onResult(res.data);
    } catch (err) {
      if (err.response) {
        setError({ status: err.response.status, message: err.response.data.detail || err.message });
      } else {
        setError({ status: null, message: err.message });
      }
      onResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-gray-800/80 backdrop-blur rounded-xl border border-gray-700/60 p-5 shadow-lg">
      <h2 className="text-lg font-semibold mb-3 text-gray-100 flex items-center gap-2">
        <span className="w-2 h-2 rounded-full bg-indigo-500"></span>
        Transaction Input
      </h2>
      <div className="mb-4">
        <label className="block text-sm font-medium mb-1 text-gray-300" htmlFor="scenario">
          Demo Scenario Preset
        </label>
        <select
          id="scenario"
          className="bg-gray-900 border border-gray-700 rounded-lg w-full p-2.5 text-gray-100 focus:ring-2 focus:ring-indigo-500 outline-none"
          value={selectedId}
          onChange={(e) => setSelectedId(e.target.value)}
        >
          {demoTransactions.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
      </div>
      <form onSubmit={handleSubmit} className="space-y-3">
        {/* Render an input for each field present in payload */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {Object.entries(payload).map(([key, val]) => (
            <div key={key}>
              <label className="block text-xs font-medium mb-1 text-gray-400" htmlFor={key}>
                {key.replace(/_/g, ' ')}
              </label>
              <input
                id={key}
                name={key}
                type={typeof val === 'number' ? 'number' : 'text'}
                step={typeof val === 'number' ? 'any' : undefined}
                className="bg-gray-900 border border-gray-700 rounded-lg w-full p-2 text-sm text-gray-100 focus:ring-2 focus:ring-indigo-500 outline-none"
                value={val ?? ''}
                onChange={handleChange}
              />
            </div>
          ))}
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full mt-4 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-semibold py-2.5 px-4 rounded-lg transition-colors shadow"
        >
          {loading ? 'Analyzing with Sentinel Engine…' : 'Analyze Transaction'}
        </button>
      </form>
      {error && <ErrorAlert status={error.status} message={error.message} />}
    </div>
  );
}

