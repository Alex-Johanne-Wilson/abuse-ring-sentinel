import React, { useEffect, useState } from 'react';
import { getHealth } from '../services/api';

export default function Header({ onToggleSidebar }) {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    getHealth()
      .then(() => setHealth('ok'))
      .catch(() => setHealth('error'));
  }, []);

  return (
    <header className="sticky top-0 z-30 w-full h-16 bg-[#070b18]/90 backdrop-blur-xl border-b border-indigo-500/20 px-4 sm:px-6 flex items-center justify-between shadow-lg">
      {/* Left: Hamburger + Brand */}
      <div className="flex items-center gap-3 sm:gap-4">
        {/* Mobile Hamburger Toggle */}
        <button
          type="button"
          onClick={onToggleSidebar}
          className="lg:hidden p-2 text-gray-400 hover:text-white rounded-lg hover:bg-slate-800/80 transition-colors"
          aria-label="Toggle Navigation Sidebar"
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>

        {/* Brand */}
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-indigo-500 via-cyan-400 to-indigo-700 p-0.5 shadow-[0_0_12px_rgba(6,182,212,0.4)] flex items-center justify-center shrink-0">
            <div className="w-full h-full bg-[#050813] rounded-[5px] flex items-center justify-center">
              <svg className="w-3.5 h-3.5 text-cyan-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 2L3 7v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-9-5z" />
              </svg>
            </div>
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-xs font-black tracking-widest text-gray-100 font-mono">
                ABUSE-RING
              </span>
              <span className="text-xs font-black tracking-widest bg-gradient-to-r from-indigo-400 to-cyan-300 bg-clip-text text-transparent font-mono">
                SENTINEL
              </span>
            </div>
            <span className="sr-only">Fraud Intelligence Console</span>
          </div>
        </div>
      </div>

      {/* Center Navigation */}
      <nav className="hidden md:flex items-center gap-1 font-mono text-xs text-gray-400">
        <a href="#overview" className="px-3 py-1.5 rounded-lg text-cyan-300 bg-indigo-950/50 border border-indigo-500/30 transition-colors">
          Overview
        </a>
        <a href="#transactions" className="px-3 py-1.5 rounded-lg hover:text-gray-200 hover:bg-slate-900/60 transition-colors">
          Transactions
        </a>
        <a href="#network" className="px-3 py-1.5 rounded-lg hover:text-gray-200 hover:bg-slate-900/60 transition-colors">
          Network
        </a>
        <a href="#evidence" className="px-3 py-1.5 rounded-lg hover:text-gray-200 hover:bg-slate-900/60 transition-colors">
          Evidence
        </a>
        <a href="#audit" className="px-3 py-1.5 rounded-lg hover:text-gray-200 hover:bg-slate-900/60 transition-colors">
          Audit
        </a>
      </nav>

      {/* Right Telemetry & Status Badges */}
      <div className="flex items-center gap-2 sm:gap-3">
        {/* API Status Badge */}
        <div
          className={`
            flex items-center gap-2 px-3 py-1 rounded-lg border text-[10px] font-mono font-bold tracking-wider transition-all
            ${
              health === 'ok'
                ? 'bg-emerald-950/40 border-emerald-500/30 text-emerald-400 shadow-[0_0_12px_rgba(16,185,129,0.2)]'
                : health === 'error'
                ? 'bg-rose-950/40 border-rose-500/30 text-rose-400'
                : 'bg-slate-900/50 border-gray-700/40 text-gray-400'
            }
          `}
        >
          <span
            className={`
              w-2 h-2 rounded-full
              ${
                health === 'ok'
                  ? 'bg-emerald-400 animate-pulse-soft shadow-[0_0_8px_rgba(52,211,153,0.9)]'
                  : health === 'error'
                  ? 'bg-rose-400'
                  : 'bg-amber-400 animate-pulse'
              }
            `}
          />
          <span className="hidden sm:inline">
            {health === 'ok' ? 'API CONNECTED' : health === 'error' ? 'API OFFLINE' : 'CHECKING API'}
          </span>
          <span className="sm:hidden">
            {health === 'ok' ? 'ONLINE' : 'OFFLINE'}
          </span>
        </div>

        {/* Engine Version Badge */}
        <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-indigo-500/20 bg-slate-950/80 text-[10px] font-mono text-gray-300">
          <span className="text-gray-500">ENGINE</span>
          <span className="text-cyan-300 font-bold">v1.0</span>
        </div>

        {/* XGBoost Badge */}
        <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-indigo-500/20 bg-slate-950/80 text-[10px] font-mono text-gray-300">
          <span className="text-gray-500">MODEL</span>
          <span className="text-indigo-400 font-bold">XGBOOST</span>
        </div>
      </div>
    </header>
  );
}