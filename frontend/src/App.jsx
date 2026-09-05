import React, { useState, useRef, useEffect } from 'react';

import Header from './components/Header.jsx';
import Sidebar from './components/Sidebar.jsx';
import SystemStatus from './components/SystemStatus.jsx';
import RiskScore from './components/RiskScore.jsx';
import NetworkVisualization from './components/NetworkVisualization.jsx';
import TransactionForm from './components/TransactionForm.jsx';
import NetworkSignals from './components/NetworkSignals.jsx';
import EvidencePanel from './components/EvidencePanel.jsx';
import ExplanationPanel from './components/ExplanationPanel.jsx';
import AuditPanel from './components/AuditPanel.jsx';
import HeroBackground from './components/HeroBackground.jsx';
import ErrorAlert from './components/ErrorAlert.jsx';

export default function App() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [lastPayload, setLastPayload] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const resultsRef = useRef(null);

  const handleResult = (response, payload) => {
    setResult(response);
    setError(null);
    if (payload) setLastPayload(payload);
  };

  const handleError = (err) => {
    setError(err);
    setResult(null);
  };

  useEffect(() => {
    if (result && resultsRef.current) {
      const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      resultsRef.current.scrollIntoView({
        behavior: reducedMotion ? 'auto' : 'smooth',
        block: 'nearest',
      });
    }
  }, [result]);

  return (
    <div className="relative min-h-screen bg-[#050711] text-gray-100 flex flex-col font-sans selection:bg-indigo-500/40 selection:text-white">
      {/* Background Ambience */}
      <HeroBackground />

      {/* Top Enterprise Navbar */}
      <Header onToggleSidebar={() => setSidebarOpen((prev) => !prev)} />

      {/* Main App Layout: Sidebar + Dashboard */}
      <div className="flex-1 flex w-full">
        {/* Left Sidebar */}
        <Sidebar
          mobileOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          activeSection="dashboard"
        />

        {/* Main Dashboard Area */}
        <main className="flex-1 min-w-0 p-4 sm:p-6 lg:p-8 space-y-6 max-w-[1600px] mx-auto w-full">
          {/* Dashboard Header Banner */}
          <div id="overview" className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-2 border-b border-indigo-500/15">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400 shadow-[0_0_8px_rgba(6,182,212,0.8)]" />
                <h1 className="text-xl sm:text-2xl font-black tracking-wider text-gray-100 uppercase font-mono">
                  FRAUD INTELLIGENCE
                </h1>
              </div>
              <p className="text-xs text-gray-400 font-mono mt-1">
                Network-aware transaction risk monitoring and abuse-ring detection.
              </p>
            </div>

            <div className="flex items-center gap-2.5 self-start sm:self-auto">
              <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-emerald-500/30 bg-emerald-950/40 text-[10px] font-mono font-bold text-emerald-400">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse-soft" />
                <span>LIVE</span>
              </div>
              <div className="px-2.5 py-1 rounded-lg border border-indigo-500/20 bg-slate-950/80 text-[10px] font-mono text-cyan-300 font-bold">
                API CONNECTED
              </div>
            </div>
          </div>

          {/* Metric Telemetry Strip */}
          <div id="status">
            <SystemStatus />
          </div>

          {/* Error Notice */}
          {error && (
            <div className="w-full">
              <ErrorAlert status={error.status} message={error.message} />
            </div>
          )}

          {/* Symmetrical 12-Column Dashboard Grid */}
          <div ref={resultsRef} className="grid grid-cols-1 lg:grid-cols-12 gap-5 sm:gap-6 items-stretch">
            {/* Row 1: Risk Overview (5 cols) + Network Intelligence (7 cols) */}
            <div className="lg:col-span-5 min-h-[340px]">
              <RiskScore
                riskScore={result ? result.risk_score : null}
                riskLevel={result ? result.risk_level : 'LOW'}
                action={result ? result.recommended_action : 'ALLOW'}
                modelProbability={result ? result.model_probability : null}
                confidence={result ? result.confidence : null}
                isStandby={!result}
                evidence={result ? result.evidence : null}
              />
            </div>

            <div id="network" className="lg:col-span-7 min-h-[340px]">
              <NetworkVisualization
                evidence={result ? result.evidence : null}
                transaction={lastPayload}
                riskLevel={result ? result.risk_level : 'LOW'}
              />
            </div>

            {/* Row 2: Transaction Analysis Sandbox (6 cols) + Network Risk Signals (6 cols) */}
            <div id="transactions" className="lg:col-span-6 min-h-[380px]">
              <TransactionForm
                onResult={handleResult}
                onError={handleError}
                onAnalyzing={setAnalyzing}
              />
            </div>

            <div id="signals" className="lg:col-span-6 min-h-[380px]">
              <NetworkSignals signals={result ? result.key_signals : []} />
            </div>

            {/* Row 3: Forensic Evidence (6 cols) + AI Investigator Briefing (6 cols) */}
            <div id="evidence" className="lg:col-span-6 min-h-[320px]">
              <EvidencePanel evidence={result ? result.evidence : null} />
            </div>

            <div className="lg:col-span-6 min-h-[320px]">
              <ExplanationPanel explanation={result ? result.explanation : null} />
            </div>

            {/* Row 4: Audit Trail (12 cols) */}
            <div id="audit" className="lg:col-span-12">
              <AuditPanel data={result} requestPayload={lastPayload} />
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}