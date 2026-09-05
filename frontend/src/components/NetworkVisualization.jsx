import React, { useEffect, useRef, useState, useCallback } from 'react';
import {
  animateNodePulse, animateDataParticle, animateNetworkBuild, prefersReducedMotion,
} from '../utils/animations';

const NODES = [
  { id: 'user', label: 'User', role: 'Transaction originator', sub: 'ORIGIN_ID' },
  { id: 'device', label: 'Device', role: 'Hardware & client fingerprint', sub: 'DEVICE_FINGERPRINT' },
  { id: 'ip', label: 'IP', role: 'Network ingress point', sub: 'INGRESS_SUBNET' },
  { id: 'beneficiary', label: 'Beneficiary', role: 'Fund destination collector', sub: 'COLLECTOR_NODE' },
  { id: 'merchant', label: 'Merchant', role: 'Payment counterparty', sub: 'SETTLEMENT' },
];

const EDGES = [
  { from: 0, to: 1 }, // User → Device
  { from: 1, to: 2 }, // Device → IP
  { from: 2, to: 3 }, // IP → Beneficiary
  { from: 3, to: 4 }, // Beneficiary → Merchant
];

const EVIDENCE_KEYS = {
  user: ['user_prior_risk'],
  device: ['device_unique_users', 'device_velocity_1h'],
  ip: ['ip_unique_users', 'ip_velocity_1h', 'shared_infra_ratio'],
  beneficiary: ['beneficiary_inflow_24h', 'beneficiary_unique_payers_24h'],
  merchant: ['amount', 'amount_to_avg_ratio', 'is_p2p'],
};

const NODE_ROLES = {
  user: 'Transaction originator identity & user behavioral profile',
  device: 'Shared device / hardware emulator velocity signals',
  ip: 'IP subnet clustering & proxy infrastructure',
  beneficiary: 'Mule funnel collector & inflow concentration',
  merchant: 'Payment counterparty & settlement nexus',
};

const RISK_ACCENT = {
  HIGH: { stroke: '#f43f5e', fill: 'rgba(244,63,94,0.18)', edge: '#fb7185', particle: '#f43f5e', label: 'FLAGGED ABUSE CLUSTER' },
  MEDIUM: { stroke: '#f59e0b', fill: 'rgba(245,158,11,0.18)', edge: '#fbbf24', particle: '#f59e0b', label: 'ELEVATED RISK NEXUS' },
  LOW: { stroke: '#10b981', fill: 'rgba(16,185,129,0.16)', edge: '#34d399', particle: '#22d3ee', label: 'NOMINAL TOPOLOGY' },
};

export default function NetworkVisualization({ evidence, transaction, riskLevel = 'LOW' }) {
  const containerRef = useRef(null);
  const nodeGroupRefs = useRef([]);
  const nodeInnerRefs = useRef([]); // Inner refs for animation (no translate override)
  const edgeDrawRefs = useRef([]);
  const pathRefs = useRef([]);
  const particleRefs = useRef([]);
  const animationsRef = useRef([]);
  const buildAnim = useRef(null);

  const [hoveredNode, setHoveredNode] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [tooltip, setTooltip] = useState(null);

  const getEvidenceForNode = useCallback((nodeId) => {
    if (!evidence) return [];
    const keys = EVIDENCE_KEYS[nodeId] || [];
    return keys
      .filter((k) => evidence[k] != null && evidence[k] !== 0 && evidence[k] !== false)
      .map((k) => ({ key: k, value: evidence[k] }));
  }, [evidence]);

  const hasEvidence = useCallback((nodeId) => getEvidenceForNode(nodeId).length > 0, [getEvidenceForNode]);

  const getNodeId = useCallback((nodeId) => {
    if (!transaction) return '';
    const map = {
      user: transaction.user_id,
      device: transaction.device_id,
      ip: transaction.ip_address,
      beneficiary: transaction.beneficiary_id,
      merchant: transaction.merchant_id,
    };
    return map[nodeId] || '';
  }, [transaction]);

  useEffect(() => {
    return () => {
      animationsRef.current.forEach((a) => { try { a?.pause?.(); } catch {} });
      try { buildAnim.current?.pause?.(); } catch {}
    };
  }, []);

  useEffect(() => {
    animationsRef.current.forEach((a) => { try { a?.pause?.(); } catch {} });
    animationsRef.current = [];
    try { buildAnim.current?.pause?.(); } catch {}

    buildAnim.current = animateNetworkBuild(
      containerRef.current,
      nodeInnerRefs.current.filter(Boolean), // animate inner groups only
      edgeDrawRefs.current.filter(Boolean)
    );

    if (prefersReducedMotion()) return;

    const pulseIntensity = riskLevel === 'HIGH' ? 1.5 : riskLevel === 'MEDIUM' ? 1.25 : 1;
    const pulse = animateNodePulse(nodeInnerRefs.current.filter(Boolean), pulseIntensity);
    if (pulse) animationsRef.current.push(pulse);

    pathRefs.current.forEach((pathEl, i) => {
      const particleEl = particleRefs.current[i];
      if (pathEl && particleEl) {
        const anim = animateDataParticle(particleEl, pathEl);
        if (anim) animationsRef.current.push(anim);
      }
    });
  }, [evidence, riskLevel]);

  // Size state for responsive SVG
  const [size, setSize] = useState({ width: 640, height: 280 });

  // Observe container size changes
  useEffect(() => {
    if (!containerRef.current) return;
    // Guard for environments where ResizeObserver is not available (e.g., Jest/jsdom)
    if (typeof ResizeObserver === 'undefined') {
      const rect = containerRef.current.getBoundingClientRect();
      const width = rect.width;
      const height = rect.height;
      if (width && height) {
        setSize({ width, height });
      }
      return;
    }
    const observer = new ResizeObserver((entries) => {
      for (let entry of entries) {
        const { width, height } = entry.contentRect;
        setSize({ width, height });
      }
    });
    observer.observe(containerRef.current);
    return () => {
      observer.disconnect();
    };
  }, []);

  // Helper for dynamic positions based on current size
  const getNodePos = (index) => {
    // Custom responsive topology layout
    const w = size.width;
    const h = size.height;
    switch (index) {
      case 0: // User (left)
        return { x: w * 0.15, y: h * 0.5 };
      case 1: // Device (upper left)
        return { x: w * 0.35, y: h * 0.3 };
      case 2: // IP (center)
        return { x: w * 0.55, y: h * 0.5 };
      case 3: // Beneficiary (lower center)
        return { x: w * 0.55, y: h * 0.8 };
      case 4: // Merchant (right)
        return { x: w * 0.75, y: h * 0.8 };
      default:
        return { x: w / 2, y: h / 2 };
    }
  };


  const handleNodeEnter = (node) => {
    setHoveredNode(node.id);
  };

  const handleNodeLeave = () => {
    setHoveredNode(null);
    setTooltip(null);
  };

  const selected = selectedNode ? NODES.find((n) => n.id === selectedNode) : null;
  const selectedEvidence = selectedNode ? getEvidenceForNode(selectedNode) : [];
  const accent = RISK_ACCENT[riskLevel] || RISK_ACCENT.LOW;

  return (
    <div className="relative h-full flex flex-col justify-between p-5 sm:p-6 rounded-2xl border border-indigo-500/20 bg-[#070e20]/90 backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Top Card Header */}
      <div className="flex items-center justify-between pb-3 border-b border-indigo-500/15">
        <div className="flex items-center gap-2.5">
          <span
            className="w-2.5 h-2.5 rounded-full animate-pulse-soft"
            style={{
              backgroundColor: accent.stroke,
              boxShadow: `0 0 10px ${accent.stroke}`,
            }}
          />
          <div>
            <h3 className="text-xs font-black uppercase tracking-[0.2em] text-gray-200">
              Network Intelligence
            </h3>
            <span className="text-[9px] font-mono text-cyan-400/80 tracking-wider">
              POINT-IN-TIME TOPOLOGY
            </span>
          </div>
        </div>

        <span
          className="text-[9px] font-mono tracking-wider px-2.5 py-1 rounded-full border font-bold"
          style={{
            color: accent.stroke,
            borderColor: `${accent.stroke}40`,
            backgroundColor: `${accent.stroke}15`,
          }}
        >
          {accent.label}
        </span>
      </div>

        {/* SVG Canvas Container */}
          <div
            ref={containerRef}
            className="relative w-full my-2 rounded-xl border border-indigo-500/15 bg-slate-950/60 p-1 overflow-hidden shadow-inner"
            style={{ minHeight: '380px', height: 'auto' }}
          >
          {/* Ambient Grid */}
          <div
            className="absolute inset-0 opacity-15 pointer-events-none"
            style={{
              backgroundImage: `
                linear-gradient(rgba(6,182,212,0.2) 1px, transparent 1px),
                linear-gradient(90deg, rgba(6,182,212,0.2) 1px, transparent 1px)
              `,
              backgroundSize: '24px 24px',
            }}
          />

          <svg viewBox={`0 0 ${size.width} ${size.height}`} className="w-full h-auto block relative z-10" aria-label="Network visualization" role="img">
            <defs>
              <filter id="topo-glow">
                <feGaussianBlur stdDeviation="3" result="b" />
                <feMerge>
                  <feMergeNode in="b" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>

              <linearGradient id="edge-grad-flow" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor={accent.stroke} stopOpacity="0.3" />
                <stop offset="50%" stopColor={accent.edge} stopOpacity="0.9" />
                <stop offset="100%" stopColor={accent.stroke} stopOpacity="0.3" />
              </linearGradient>
            </defs>

          {/* Symmetrical Topology Edges */}
          {EDGES.map((edge, i) => {
            const from = getNodePos(edge.from);
            const to = getNodePos(edge.to);
            const hi = hoveredNode && (NODES[edge.from].id === hoveredNode || NODES[edge.to].id === hoveredNode);
            const edgeColor = hi ? '#38bdf8' : 'url(#edge-grad-flow)';

            return (
              <g key={`edge-${i}`}>
                {/* Background Shadow Line */}
                <line x1={from.x} y1={from.y} x2={to.x} y2={to.y} stroke="#0b1329" strokeWidth="4" opacity="0.8" />
                {/* Dynamic Dashed Line */}
                <line
                  ref={(el) => { edgeDrawRefs.current[i] = el; }}
                  x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                  stroke={edgeColor}
                  strokeWidth={hi ? 2.2 : 1.4}
                  strokeDasharray="5 5"
                  className="animate-dash-flow"
                  opacity={hi ? 1 : 0.75}
                />
                <path ref={(el) => { pathRefs.current[i] = el; }} d={`M${from.x},${from.y} L${to.x},${to.y}`} fill="none" />
                {/* Particle */}
                <circle
                  ref={(el) => { particleRefs.current[i] = el; }}
                  r="3.2"
                  fill={accent.particle}
                  filter="url(#topo-glow)"
                  opacity="0.9"
                  cx={from.x}
                  cy={from.y}
                />
              </g>
            );
          })}

          {/* Symmetrical Topology Nodes */}
          {NODES.map((node, i) => {
            const { x, y } = getNodePos(i);
            const active = hasEvidence(node.id);
            const isHovered = hoveredNode === node.id;
            const isSelected = selectedNode === node.id;
            const nodeColor = active ? accent.stroke : '#6366f1';
            const nodeFill = active ? accent.fill : 'rgba(99,102,241,0.12)';
            const displayId = getNodeId(node.id);

            return (
              <g
                key={node.id}
                className="cursor-pointer"
                transform={`translate(${x}, ${y})`}
                onMouseEnter={() => handleNodeEnter(node)}
                onMouseLeave={handleNodeLeave}
                onClick={() => setSelectedNode(isSelected ? null : node.id)}
                onTouchEnd={(e) => { e.preventDefault(); setSelectedNode(isSelected ? null : node.id); }}
              >
                {/* Inner group for animation only */}
                <g ref={(el) => { nodeInnerRefs.current[i] = el; }}>
                  {/* Outer Ring */}
                  <circle
                    r={isHovered || isSelected ? 22 : 17}
                    fill="none"
                    stroke={nodeColor}
                    strokeWidth={isHovered ? 2 : 1}
                    opacity={active || isHovered ? 0.7 : 0.25}
                  />

                  {/* Core Disk */}
                  <circle
                    r={isHovered || isSelected ? 13 : 11}
                    fill={nodeFill}
                    stroke={nodeColor}
                    strokeWidth="1.6"
                    filter={isHovered || active ? 'url(#topo-glow)' : undefined}
                  />

                  {/* Center Node Dot */}
                  <circle r="3" fill={nodeColor} opacity={active ? 1 : 0.8} />

                  {/* Node Label */}
                  <text
                    y={24}
                    textAnchor="middle"
                    fill="#f1f5f9"
                    fontSize="8.5"
                    fontWeight="800"
                    letterSpacing="0.8"
                    fontFamily="Inter, sans-serif"
                  >
                    {node.label.toUpperCase()}
                  </text>

                  {/* Sub Role Code */}
                  <text
                    y={34}
                    textAnchor="middle"
                    fill="#94a3b8"
                    fontSize="6.5"
                    fontWeight="600"
                    fontFamily="JetBrains Mono, monospace"
                  >
                    {node.sub}
                  </text>

                  {/* Transaction Node ID snippet */}
                  {displayId && (
                    <text
                      y={43}
                      textAnchor="middle"
                      fill={active ? '#38bdf8' : '#64748b'}
                      fontSize="6"
                      fontFamily="JetBrains Mono, monospace"
                    >
                      {displayId.length > 10 ? `${displayId.slice(0, 10)}…` : displayId}
                    </text>
                  )}
                </g>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Selected Node Inspector Drawer */}
      {selected && (
        <div className="mt-2 p-3.5 rounded-xl border border-indigo-500/25 bg-slate-950/90 backdrop-blur-md">
          <div className="flex items-start justify-between gap-2">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                <span className="text-xs font-black text-cyan-300 uppercase tracking-wider font-mono">
                  {selected.label} NODE INSPECTION
                </span>
              </div>
            <div className="p-2 rounded-lg bg-slate-950/70 border border-indigo-500/15">
              <div className="text-[8.5px] uppercase tracking-wider text-gray-400 font-semibold">RISK LEVEL</div>
              <div className={`text-base font-black tracking-wider mt-0.5 ${false ? 'text-gray-500' : 'text-emerald-400'}`}>{riskLevel}</div>
            </div>
            <div className="p-2 rounded-lg bg-slate-950/70 border border-indigo-500/15">
              <div className="text-[8.5px] uppercase tracking-wider text-gray-400 font-semibold">ACTION</div>
              <div className={`text-base font-black tracking-wider mt-0.5 ${false ? 'text-gray-500' : 'text-emerald-400'}`}>{'ALLOW'}</div>
            </div>
              <div className="font-mono text-xs text-gray-200 mt-0.5 font-bold">
                {getNodeId(selected.id) || 'Derived Topology Entity'}
              </div>
            </div>
            <button
              type="button"
              onClick={() => setSelectedNode(null)}
              className="text-gray-400 hover:text-white px-2 py-0.5 rounded bg-slate-900 border border-indigo-500/20 text-xs font-mono"
            >
              ✕ CLOSE
            </button>
          </div>

          <div className="mt-1.5 text-[10px] text-gray-400 font-mono">
            ROLE: <span className="text-gray-200">{NODE_ROLES[selected.id]}</span>
          </div>

          {selectedEvidence.length > 0 ? (
            <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-1.5">
              {selectedEvidence.map(({ key, value }) => (
                <div key={key} className="p-2 rounded-lg bg-slate-900/80 border border-indigo-500/20 flex justify-between items-center text-xs font-mono">
                  <span className="text-gray-400">{key.replace(/_/g, ' ').toUpperCase()}</span>
                  <span className="text-cyan-300 font-bold">{String(value)}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="mt-1.5 text-[9px] text-gray-500 italic font-mono">No direct anomaly signals recorded on this node for this transaction.</p>
          )}
        </div>
      )}
    </div>
  );
}
