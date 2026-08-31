// src/App.jsx
import React, { useState } from 'react';
import Header from './components/Header.jsx';
import SystemStatus from './components/SystemStatus.jsx';
import TransactionForm from './components/TransactionForm.jsx';
import ResultPanel from './components/ResultPanel.jsx';
import EmptyState from './components/EmptyState.jsx';
import ErrorAlert from './components/ErrorAlert.jsx';

export default function App() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleResult = (res) => {
    setResult(res);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 p-6">
      <Header />
      <div className="max-w-7xl mx-auto space-y-6">
        <SystemStatus />
        <div className="grid lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5">
            <TransactionForm onResult={handleResult} />
          </div>
          <div className="lg:col-span-7">
            {error && <ErrorAlert status={error.status} message={error.message} />}
            {result ? <ResultPanel result={result} /> : <EmptyState />}
          </div>
        </div>
      </div>
    </div>
  );
}

