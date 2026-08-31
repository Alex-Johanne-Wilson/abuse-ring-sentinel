// src/components/NetworkVisualization.jsx
import React, { useEffect, useRef } from 'react';
import { animateNodePulse } from '../utils/animations';

/**
 * Simple network graph: User → Device → IP → Beneficiary → Merchant.
 * The component highlights nodes that have corresponding evidence entries.
 * Evidence is expected to be an object where keys may include the node names.
 */
export default function NetworkVisualization({ evidence }) {
  const nodeRefs = useRef([]);

  // Start continuous pulse animation unless reduced motion is enabled
  useEffect(() => {
    if (nodeRefs.current.length) {
      animateNodePulse(nodeRefs.current);
    }
  }, []);

  // Helper to determine if node has evidence data
  const hasEvidence = (key) => {
    if (!evidence) return false;
    // Simple heuristic: check if any evidence field includes the key name
    const lowerKey = key.toLowerCase();
    return Object.keys(evidence).some((k) => k.toLowerCase().includes(lowerKey));
  };

  const nodes = [
    { id: 'user', label: 'User' },
    { id: 'device', label: 'Device' },
    { id: 'ip', label: 'IP' },
    { id: 'beneficiary', label: 'Beneficiary' },
    { id: 'merchant', label: 'Merchant' },
  ];

  const nodeSize = 40;
  const spacing = 120;

  return (
    <svg
      viewBox="0 0 600 100"
      className="w-full h-32 overflow-visible"
      aria-label="Network visualization"
    >
      {/* Connections */}
      {nodes.slice(0, -1).map((_, i) => (
        <line
          key={`link-${i}`}
          x1={i * spacing + nodeSize / 2}
          y1={50}
          x2={(i + 1) * spacing + nodeSize / 2}
          y2={50}
          stroke="#555"
          strokeWidth={2}
        />
      ))}
      {/* Nodes */}
      {nodes.map((node, i) => {
        const active = hasEvidence(node.id);
        const fill = active ? '#34d399' : '#888888'; // teal for active, grey otherwise
        return (
          <g
            key={node.id}
            transform={`translate(${i * spacing}, 0)`}
            ref={(el) => (nodeRefs.current[i] = el)}
          >
            <circle cx={nodeSize / 2} cy={50} r={nodeSize / 2} fill={fill} className="node" />
            <text
              x={nodeSize / 2}
              y={90}
              textAnchor="middle"
              fill="#e5e7eb"
              fontSize={12}
              fontFamily="Inter, sans-serif"
            >
              {node.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
