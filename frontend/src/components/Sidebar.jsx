import React from 'react';

const NAV_ITEMS = [
  {
    category: 'OVERVIEW',
    items: [
      { id: 'dashboard', label: 'Dashboard', icon: 'M3 3h7v9H3V3zm11 0h7v5h-7V3zm0 9h7v9h-7v-9zM3 16h7v5H3v-5z', active: true, href: '#overview' },
      { id: 'transactions', label: 'Transactions', icon: 'M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2zm0 4h16V6H4v2zm0 4h10v6H4v-6z', href: '#transactions' },
      { id: 'network', label: 'Network Intelligence', icon: 'M12 2a3 3 0 100 6 3 3 0 000-6zm-6 9a3 3 0 100 6 3 3 0 000-6zm12 0a3 3 0 100 6 3 3 0 000-6zm-6 9a3 3 0 100 6 3 3 0 000-6zM12 8v3m-4.5 1.5l3 1.5m3-1.5l-3 1.5m-1.5 3v3', href: '#network' },
      { id: 'signals', label: 'Risk Signals', icon: 'M13 10V3L4 14h7v7l9-11h-7z', href: '#signals' },
    ],
  },
  {
    category: 'INVESTIGATION',
    items: [
      { id: 'analyze', label: 'Analyze Transaction', icon: 'M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z', href: '#transactions' },
      { id: 'evidence', label: 'Forensic Evidence', icon: 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z', href: '#evidence' },
      { id: 'audit', label: 'Audit Trail', icon: 'M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z', href: '#audit' },
    ],
  },
  {
    category: 'SYSTEM',
    items: [
      { id: 'health', label: 'API Health', icon: 'M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z', href: '#status' },
      { id: 'model', label: 'ML Model', icon: 'M9 3v2m6-2v2M9 19v2m6-2v2M3 9h2m-2 6h2m14-6h2m-2 6h2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z', href: '#status' },
      { id: 'status', label: 'System Status', icon: 'M5 12h14M12 5l7 7-7 7', href: '#status' },
    ],
  },
];

export default function Sidebar({ mobileOpen, onClose, activeSection = 'dashboard' }) {
  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/70 backdrop-blur-sm lg:hidden transition-opacity"
          onClick={onClose}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`
          fixed top-0 bottom-0 left-0 z-50 w-64 bg-[#070b18] border-r border-indigo-500/15
          flex flex-col justify-between transition-transform duration-300 ease-in-out
          lg:translate-x-0 lg:static lg:z-auto lg:w-60 xl:w-64 shrink-0
          ${mobileOpen ? 'translate-x-0' : '-translate-x-full'}
        `}
      >
        {/* Top Logo / Brand in Sidebar */}
        <div>
          <div className="flex items-center justify-between h-16 px-5 border-b border-indigo-500/15 bg-[#050813]/60">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 via-cyan-400 to-indigo-700 p-0.5 shadow-[0_0_12px_rgba(6,182,212,0.5)] flex items-center justify-center">
                <div className="w-full h-full bg-[#050813] rounded-[6px] flex items-center justify-center">
                  <svg className="w-4 h-4 text-cyan-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M12 2L3 7v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V7l-9-5z" />
                  </svg>
                </div>
              </div>
              <div>
                <div className="text-xs font-black tracking-wider text-gray-100 uppercase font-mono">
                  SENTINEL
                </div>
                <div className="text-[9px] text-cyan-400 font-mono tracking-widest uppercase">
                  SOC v1.0
                </div>
              </div>
            </div>

            {/* Mobile close button */}
            <button
              type="button"
              onClick={onClose}
              className="lg:hidden text-gray-400 hover:text-white p-1 rounded-md"
              aria-label="Close sidebar"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          {/* Navigation Categories */}
          <nav className="p-3.5 space-y-6 overflow-y-auto max-h-[calc(100vh-140px)]">
            {NAV_ITEMS.map((section) => (
              <div key={section.category}>
                <div className="px-3 mb-2 text-[9px] font-mono uppercase tracking-[0.22em] font-bold text-gray-500">
                  {section.category}
                </div>
                <div className="space-y-1">
                  {section.items.map((item) => {
                    const isActive = activeSection === item.id || (item.active && activeSection === 'dashboard');
                    return (
                      <a
                        key={item.id}
                        href={item.href}
                        onClick={() => onClose?.()}
                        className={`
                          group flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-all duration-200
                          ${
                            isActive
                              ? 'bg-gradient-to-r from-indigo-950/80 to-slate-900 border border-indigo-500/30 text-cyan-300 shadow-[0_0_15px_-3px_rgba(6,182,212,0.25)]'
                              : 'text-gray-400 hover:text-gray-200 hover:bg-slate-900/60 border border-transparent'
                          }
                        `}
                      >
                        <svg
                          className={`w-4 h-4 shrink-0 transition-colors ${
                            isActive ? 'text-cyan-400' : 'text-gray-500 group-hover:text-indigo-400'
                          }`}
                          fill="none"
                          viewBox="0 0 24 24"
                          stroke="currentColor"
                          strokeWidth="1.8"
                        >
                          <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
                        </svg>
                        <span className="truncate">{item.label}</span>
                        {isActive && (
                          <span className="ml-auto w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-[0_0_6px_rgba(6,182,212,0.9)]" />
                        )}
                      </a>
                    );
                  })}
                </div>
              </div>
            ))}
          </nav>
        </div>

        {/* Bottom System Identity Card */}
        <div className="p-3.5 border-t border-indigo-500/15 bg-[#050813]/60">
          <div className="p-2.5 rounded-lg border border-indigo-500/20 bg-slate-950/80 flex items-center justify-between text-[10px] font-mono">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-soft" />
              <span className="text-gray-300 font-bold">XGB-DEFENSE</span>
            </div>
            <span className="text-gray-500 text-[9px]">ACTIVE</span>
          </div>
        </div>
      </aside>
    </>
  );
}
