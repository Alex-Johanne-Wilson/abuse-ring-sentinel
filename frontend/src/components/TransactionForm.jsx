import React, { useState, useEffect, useRef } from 'react';
import { demoTransactions } from '../data/demoTransactions';
import { scoreTransaction } from '../services/api';
import {
  animateLoadingSpinner,
  animateScanLine,
  animateFieldUpdate,
} from '../utils/animations';
import ErrorAlert from './ErrorAlert';

const DEMO_CASES = [
  { id: 'normal', label: 'NORMAL', desc: 'Baseline normal flow' },
  { id: 'lookalike', label: 'SHARED DEVICE', desc: 'Device overlap anomaly' },
  { id: 'suspicious', label: 'HIGH VELOCITY', desc: 'Rapid transaction burst' },
  { id: 'fraudring', label: 'BURST COLLUSION', desc: 'Coordinated abuse ring' },
  { id: 'mule', label: 'MULE FUNNEL', desc: 'Beneficiary funnel node' },
];

const FIELD_SECTIONS = [
  {
    title: 'USER / DEVICE',
    code: 'IDENTITY',
    fields: ['transaction_id', 'user_id', 'device_id'],
  },
  {
    title: 'TRANSACTION',
    code: 'TEMPORAL',
    fields: ['amount', 'timestamp', 'transaction_frequency'],
  },
  {
    title: 'PAYMENT',
    code: 'ROUTING',
    fields: ['merchant_id', 'payment_method', 'beneficiary_id'],
  },
  {
    title: 'NETWORK',
    code: 'TOPOLOGY',
    fields: ['ip_address', 'location', 'account_age_days'],
  },
];

const FIELD_LABELS = {
  transaction_id: 'Transaction ID',
  user_id: 'User ID',
  device_id: 'Device ID',
  amount: 'Amount (₹)',
  timestamp: 'Timestamp',
  transaction_frequency: 'Velocity Freq',
  merchant_id: 'Merchant ID',
  payment_method: 'Payment Method',
  beneficiary_id: 'Beneficiary ID',
  ip_address: 'IP Address',
  location: 'Geo Location',
  account_age_days: 'Account Age (Days)',
};

export default function TransactionForm({ onResult, onError, onAnalyzing }) {
  const [selectedId, setSelectedId] = useState(demoTransactions[0].id);
  const [payload, setPayload] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const spinnerRef = useRef(null);
  const scanRef = useRef(null);
  const formRef = useRef(null);
  const spinnerAnim = useRef(null);
  const scanAnim = useRef(null);

  useEffect(() => {
    const demo = demoTransactions.find((item) => item.id === selectedId);
    setPayload(demo ? { ...demo.payload } : {});

    if (formRef.current) {
      const inputs = formRef.current.querySelectorAll('.sentinel-input');
      animateFieldUpdate(Array.from(inputs));
    }
  }, [selectedId]);

  useEffect(() => {
    if (loading && spinnerRef.current) {
      spinnerAnim.current = animateLoadingSpinner(spinnerRef.current);
    } else {
      try { spinnerAnim.current?.pause?.(); } catch {}
    }

    if (loading && scanRef.current) {
      scanAnim.current = animateScanLine(scanRef.current);
    } else {
      try { scanAnim.current?.pause?.(); } catch {}
    }

    return () => {
      try {
        spinnerAnim.current?.pause?.();
        scanAnim.current?.pause?.();
      } catch {}
    };
  }, [loading]);

  useEffect(() => {
    onAnalyzing?.(loading);
  }, [loading, onAnalyzing]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setPayload((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (loading) return;

    setLoading(true);
    setError(null);
    onError?.(null);

    try {
      const response = await scoreTransaction(payload);
      onResult?.(response.data, payload);
    } catch (err) {
      const errorObject = err.response
        ? {
            status: err.response.status,
            message: err.response.data?.detail || err.message,
          }
        : {
            status: null,
            message: err.message || 'Unable to connect to fraud scoring engine.',
          };
      setError(errorObject);
      onError?.(errorObject);
      onResult?.(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative h-full flex flex-col justify-between p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div>
        <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15 mb-4">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-indigo-400 shadow-[0_0_8px_rgba(99,102,241,0.8)]" />
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
              Transaction Analysis
            </h3>
          </div>
          <span className="text-[9px] font-mono text-gray-400 uppercase tracking-wider">
            SANDBOX ENGINE
          </span>
        </div>

        {/* Investigation Scenarios Pills */}
        <div className="mb-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[9px] uppercase tracking-[0.18em] font-bold text-gray-400 font-mono">
              Investigation Scenarios
            </span>
            <span className="text-[8px] font-mono text-cyan-400/80">PRESET VECTORS</span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-1.5" role="tablist">
            {DEMO_CASES.map((item) => {
              const active = selectedId === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  disabled={loading}
                  onClick={() => setSelectedId(item.id)}
                  className={`
                    p-2 rounded-lg border text-left transition-all duration-200 flex flex-col justify-between
                    ${
                      active
                        ? 'border-cyan-400/60 bg-gradient-to-r from-indigo-950/90 to-slate-900 shadow-[0_0_12px_rgba(6,182,212,0.3)]'
                        : 'border-indigo-500/15 bg-slate-950/60 hover:border-indigo-500/35 hover:bg-slate-900/60'
                    }
                    ${loading ? 'opacity-50 cursor-wait' : 'cursor-pointer'}
                  `}
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className={`text-[9.5px] font-black font-mono tracking-wider ${active ? 'text-cyan-300' : 'text-gray-300'}`}>
                      {item.label}
                    </span>
                    <span className={`w-1.5 h-1.5 rounded-full ${active ? 'bg-cyan-400 shadow-[0_0_6px_rgba(6,182,212,0.9)]' : 'bg-gray-700'}`} />
                  </div>
                  <span className="text-[7.5px] text-gray-500 truncate mt-1">
                    {item.desc}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Symmetrical 2-Column Input Grid */}
        <form ref={formRef} onSubmit={handleSubmit} className="space-y-3.5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {FIELD_SECTIONS.map((sec) => (
              <div key={sec.title} className="p-3 rounded-xl border border-indigo-500/15 bg-slate-950/60 space-y-2">
                <div className="flex items-center justify-between pb-1.5 border-b border-indigo-500/10 text-[8.5px] font-mono">
                  <span className="uppercase font-bold text-indigo-300 tracking-wider">{sec.title}</span>
                  <span className="text-gray-600 font-semibold">{sec.code}</span>
                </div>
                <div className="space-y-1.5">
                  {sec.fields.map((fKey) => {
                    const val = payload[fKey];
                    return (
                      <div key={fKey}>
                        <label htmlFor={fKey} className="flex justify-between text-[8px] uppercase tracking-wider font-mono text-gray-400 mb-0.5">
                          <span>{FIELD_LABELS[fKey] || fKey}</span>
                        </label>
                        <input
                          id={fKey}
                          name={fKey}
                          type={typeof val === 'number' ? 'number' : 'text'}
                          step={typeof val === 'number' ? 'any' : undefined}
                          value={val ?? ''}
                          onChange={handleChange}
                          disabled={loading}
                          className="sentinel-input py-1 px-2.5 text-xs font-mono"
                        />
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>

          {/* Action CTA Button */}
          <button
            type="submit"
            disabled={loading}
            className={`
              analyze-cta group relative overflow-hidden py-3
              ${loading ? 'analyze-cta-loading' : ''}
            `}
          >
            {loading && (
              <span ref={scanRef} className="analyze-scan-line" aria-hidden="true" />
            )}
            {loading ? (
              <span className="flex items-center justify-center gap-2.5 relative z-10 font-mono">
                <svg ref={spinnerRef} className="w-4 h-4 animate-spin text-cyan-300" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="9" stroke="currentColor" strokeWidth="2" strokeDasharray="28 28" strokeLinecap="round" />
                </svg>
                <span>ANALYZING NETWORK...</span>
              </span>
            ) : (
              <span className="flex items-center justify-center gap-2 relative z-10 font-mono tracking-wider">
                <span className="w-2 h-2 rounded-full bg-white shadow-[0_0_8px_rgba(255,255,255,0.8)]" />
                <span>ANALYZE TRANSACTION</span>
                <svg className="w-3.5 h-3.5 transition-transform group-hover:translate-x-1" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M3 10a.75.75 0 01.75-.75h10.638L10.23 5.29a.75.75 0 111.04-1.08l5.5 5.25a.75.75 0 010 1.08l-5.5 5.25a.75.75 0 11-1.04-1.08l4.158-3.96H3.75A.75.75 0 013 10z" clipRule="evenodd" />
                </svg>
              </span>
            )}
          </button>
        </form>
      </div>

      {error && (
        <div className="mt-3">
          <ErrorAlert status={error.status} message={error.message} />
        </div>
      )}
    </div>
  );
}