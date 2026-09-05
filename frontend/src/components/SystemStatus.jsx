import React, { useEffect, useState, useRef } from 'react';
import { getHealth, getModelInfo } from '../services/api';
import { animateStaggerIn, animateLatency } from '../utils/animations';

export default function SystemStatus() {
  const [health, setHealth] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [latency, setLatency] = useState(null);
  const cardsRef = useRef(null);
  const latencyRef = useRef(null);

  useEffect(() => {
    const start = performance.now();
    getHealth()
      .then(() => {
        const ms = Math.round(performance.now() - start);
        setLatency(ms);
        setHealth('ok');
      })
      .catch((err) => {
        setHealth(err.response?.status === 503 ? 'unavailable' : 'error');
      });
    getModelInfo().then((res) => setModelInfo(res.data)).catch(() => {});
  }, []);

  useEffect(() => {
    if (latencyRef.current && latency !== null) {
      animateLatency(latencyRef.current, `${latency} ms`);
    }
  }, [latency]);

  useEffect(() => {
    if (health && cardsRef.current) {
      animateStaggerIn(Array.from(cardsRef.current.querySelectorAll('.metric-strip-card')));
    }
  }, [health, modelInfo]);

  const engineVer = modelInfo?.engine_version
    ? (String(modelInfo.engine_version).startsWith('v') ? modelInfo.engine_version : `v${modelInfo.engine_version}`)
    : 'v1.0';

  const items = [
    {
      label: 'API STATUS',
      value: health === 'ok' ? 'CONNECTED' : health === 'unavailable' ? 'UNAVAILABLE' : health === 'error' ? 'OFFLINE' : 'CONNECTING',
      sub: 'GATEWAY',
      color: health === 'ok' ? 'text-emerald-400' : 'text-rose-400',
      accent: health === 'ok' ? '#10b981' : '#f43f5e',
      dot: true,
    },
    {
      label: 'NETWORK STATE',
      value: health === 'ok' ? 'READY' : 'STANDBY',
      sub: 'TOPOLOGY',
      color: 'text-cyan-400',
      accent: '#22d3ee',
      dot: false,
    },
    {
      label: 'MODEL',
      value: modelInfo?.model || 'network_aware_xgboost',
      sub: 'INFERENCE',
      color: 'text-indigo-300',
      mono: true,
      accent: '#818cf8',
      dot: false,
    },
    {
      label: 'ENGINE',
      value: engineVer,
      sub: 'DECISION',
      color: 'text-gray-100',
      mono: true,
      accent: '#94a3b8',
      dot: false,
    },
    {
      label: 'FEATURES',
      value: modelInfo?.features != null ? `${modelInfo.features} SIGNALS` : '55 SIGNALS',
      sub: 'STREAMING',
      color: 'text-cyan-300',
      mono: true,
      accent: '#38bdf8',
      dot: false,
    },
    {
      label: 'LATENCY',
      value: latency !== null ? `${latency} ms` : '—',
      sub: 'ROUNDTRIP',
      color: latency !== null && latency < 150 ? 'text-emerald-400' : latency !== null ? 'text-amber-400' : 'text-gray-400',
      mono: true,
      ref: latencyRef,
      accent: latency !== null && latency < 150 ? '#10b981' : '#f59e0b',
      dot: false,
    },
  ];

  return (
    <section aria-label="System Status" className="w-full">
      <div className="sr-only">System Status</div>
      <div
        ref={cardsRef}
        className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4"
      >
        {items.map((item) => (
          <div
            key={item.label}
            className="metric-strip-card group relative p-3 sm:p-3.5 rounded-xl border border-indigo-500/15 bg-[#0a0f1f]/80 backdrop-blur-md overflow-hidden transition-all duration-200 hover:border-indigo-500/35 hover:bg-[#0d1429]/90 shadow-sm flex flex-col justify-between min-h-[74px]"
          >
            {/* Top subtle accent bar */}
            <div
              className="absolute top-0 left-0 right-0 h-[2px] opacity-60 group-hover:opacity-100 transition-opacity"
              style={{ backgroundColor: item.accent }}
            />

            <div className="flex items-center justify-between gap-1 mb-1">
              <span className="text-[9px] uppercase tracking-wider text-gray-400 font-bold font-mono truncate">
                {item.label}
              </span>
              <span className="text-[8px] font-mono text-gray-500 px-1 rounded bg-slate-900/60 border border-indigo-500/10">
                {item.sub}
              </span>
            </div>

            <div className="flex items-center gap-1.5 mt-auto">
              {item.dot && (
                <span
                  className="w-1.5 h-1.5 rounded-full shrink-0 animate-pulse-soft"
                  style={{ backgroundColor: item.accent }}
                />
              )}
              <div
                ref={item.ref}
                className={`text-xs sm:text-sm font-black tracking-wide truncate ${item.color} ${
                  item.mono ? 'font-mono text-xs' : ''
                }`}
                title={String(item.value)}
              >
                {item.value}
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
