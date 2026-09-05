import React, { useEffect, useRef } from 'react';
import {
  animateNodePulse,
  animateDataParticle,
  animateNetworkBuild,
  prefersReducedMotion,
} from '../utils/animations';

const NODES = [
  { label: 'USER', x: 70, y: 70 },
  { label: 'DEVICE', x: 200, y: 70 },
  { label: 'IP', x: 330, y: 70 },
  { label: 'BENEFICIARY', x: 460, y: 70 },
  { label: 'MERCHANT', x: 590, y: 70 },
];

export default function EmptyState({ analyzing = false }) {
  const nodeRefs = useRef([]);
  const edgeRefs = useRef([]);
  const pathRefs = useRef([]);
  const particleRefs = useRef([]);
  const containerRef = useRef(null);
  const animationRefs = useRef([]);

  useEffect(() => {
    if (prefersReducedMotion()) return;

    animationRefs.current.forEach((a) => { try { a?.pause?.(); } catch {} });
    animationRefs.current = [];

    const pulse = animateNodePulse(nodeRefs.current.filter(Boolean), analyzing ? 1.4 : 1);
    if (pulse) animationRefs.current.push(pulse);

    if (analyzing) {
      const build = animateNetworkBuild(
        containerRef.current,
        nodeRefs.current.filter(Boolean),
        edgeRefs.current.filter(Boolean)
      );
      if (build) animationRefs.current.push(build);
    }

    pathRefs.current.forEach((path, i) => {
      const particle = particleRefs.current[i];
      if (path && particle) {
        const a = animateDataParticle(particle, path);
        if (a) animationRefs.current.push(a);
      }
    });

    return () => {
      animationRefs.current.forEach((a) => { try { a?.pause?.(); } catch {} });
    };
  }, [analyzing]);

  return (
    <div className="relative p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden flex flex-col justify-between h-full">
      {/* Header */}
      <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15 mb-3">
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full ${analyzing ? 'bg-cyan-400 animate-pulse' : 'bg-emerald-400 animate-pulse-soft'}`} />
          <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
            {analyzing ? 'ANALYZING THREAT CLUSTER' : 'READY FOR INVESTIGATION'}
          </h3>
        </div>
        <span className="text-[9px] font-mono text-cyan-400 uppercase tracking-wider">
          {analyzing ? 'SCANNING' : 'STANDBY'}
        </span>
      </div>

      {/* Mini Network Topology Visualizer */}
      <div ref={containerRef} className="relative rounded-xl border border-indigo-500/15 bg-slate-950/70 p-2 overflow-hidden my-2">
        <svg viewBox="0 0 660 140" className="w-full h-auto" aria-hidden="true">
          <defs>
            <filter id="mini-glow">
              <feGaussianBlur stdDeviation="2" result="b" />
              <feMerge>
                <feMergeNode in="b" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            <linearGradient id="mini-edge-flow" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#6366f1" stopOpacity="0.3" />
              <stop offset="50%" stopColor="#22d3ee" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#6366f1" stopOpacity="0.3" />
            </linearGradient>
          </defs>

          {NODES.slice(0, -1).map((node, i) => {
            const next = NODES[i + 1];
            return (
              <g key={`edge-${i}`}>
                <line
                  ref={(el) => { edgeRefs.current[i] = el; }}
                  x1={node.x} y1={node.y} x2={next.x} y2={next.y}
                  stroke="url(#mini-edge-flow)"
                  strokeWidth="1.5"
                  strokeDasharray="4 4"
                  className={analyzing ? 'animate-dash-flow' : ''}
                />
                <path ref={(el) => { pathRefs.current[i] = el; }} d={`M${node.x},${node.y} L${next.x},${next.y}`} fill="none" />
                <circle
                  ref={(el) => { particleRefs.current[i] = el; }}
                  r="3"
                  fill="#22d3ee"
                  filter="url(#mini-glow)"
                  cx={node.x}
                  cy={node.y}
                />
              </g>
            );
          })}

          {NODES.map((node, i) => (
            <g
              key={node.label}
              ref={(el) => { nodeRefs.current[i] = el; }}
              transform={`translate(${node.x}, ${node.y})`}
            >
              <circle r="14" fill="rgba(99,102,241,0.15)" stroke="#6366f1" strokeWidth="1.2" />
              <circle r="4" fill="#22d3ee" />
              <text y="24" textAnchor="middle" fill="#94a3b8" fontSize="8" fontWeight="700" fontFamily="Inter, sans-serif">
                {node.label}
              </text>
            </g>
          ))}
        </svg>
      </div>

      {/* Description */}
      <div className="text-center py-2">
        <div className="text-sm font-bold font-mono text-gray-200">
          SENTINEL <span className="text-cyan-400">READY</span>
        </div>
        <p className="text-xs text-gray-400 font-sans mt-1 max-w-sm mx-auto">
          Select an investigation scenario or enter custom parameters to begin network-aware risk analysis.
        </p>
      </div>

      {/* Bottom Status */}
      <div className="pt-2 border-t border-indigo-500/15 flex items-center justify-between text-[9px] font-mono text-gray-500">
        <span>TOPOLOGY: 5 NODES</span>
        <span>ENGINE: v1.0 XGBOOST</span>
      </div>
    </div>
  );
}