// src/tests/components.test.jsx
import React from 'react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';

import Header from '../components/Header';
import SystemStatus from '../components/SystemStatus';
import DecisionBanner from '../components/DecisionBanner';
import RiskScore from '../components/RiskScore';
import NetworkVisualization from '../components/NetworkVisualization';
import NetworkSignals from '../components/NetworkSignals';
import EvidencePanel from '../components/EvidencePanel';
import ExplanationPanel from '../components/ExplanationPanel';
import AuditPanel from '../components/AuditPanel';
import ErrorAlert from '../components/ErrorAlert';
import EmptyState from '../components/EmptyState';
import ResultPanel from '../components/ResultPanel';

// Mock API service
vi.mock('../services/api', () => ({
  getHealth: vi.fn(() => Promise.resolve({ data: { status: 'healthy' } })),
  getModelInfo: vi.fn(() =>
    Promise.resolve({
      data: {
        model: 'Sentinel-XGB-Network-v1',
        engine_version: '1.0.0',
        features: 15,
      },
    })
  ),
  scoreTransaction: vi.fn(() => Promise.resolve({ data: {} })),
}));

// Mock animations for deterministic DOM tests
vi.mock('../utils/animations', () => ({
  animateStatusIndicator: vi.fn(),
  animateRiskScore: vi.fn((el, score) => {
    if (el) el.textContent = String(score);
  }),
  animatePanelIn: vi.fn(),
  animateNodePulse: vi.fn(),
  animateLoadingSpinner: vi.fn(),
  prefersReducedMotion: vi.fn(() => false),
}));


describe('Header Component', () => {
  it('renders title and subtitle', () => {
    render(<Header />);
    expect(screen.getByText(/AI Risk Manager – Abuse‑Ring Sentinel/i)).toBeDefined();
    expect(screen.getByText(/fraud‑risk intelligence/i)).toBeDefined();
  });
});

describe('SystemStatus Component', () => {
  it('renders system status container', () => {
    render(<SystemStatus />);
    expect(screen.getByText(/System Status/i)).toBeDefined();
  });
});


describe('DecisionBanner Component', () => {
  it('renders risk level and recommended action badges correctly', () => {
    render(<DecisionBanner riskLevel="HIGH" action="HOLD" />);
    expect(screen.getByText(/Risk Level: HIGH/i)).toBeDefined();
    expect(screen.getByText(/Action: HOLD/i)).toBeDefined();
  });

  it('renders low risk allow badges correctly', () => {
    render(<DecisionBanner riskLevel="LOW" action="ALLOW" />);
    expect(screen.getByText(/Risk Level: LOW/i)).toBeDefined();
    expect(screen.getByText(/Action: ALLOW/i)).toBeDefined();
  });
});

describe('RiskScore Component', () => {
  it('renders score and label', () => {
    render(<RiskScore riskScore={85} riskLevel="HIGH" />);
    expect(screen.getByText(/Sentinel Risk Score/i)).toBeDefined();
    expect(screen.getByText('85')).toBeDefined();
  });
});

describe('NetworkVisualization Component', () => {
  it('renders topology nodes and links', () => {
    const { container } = render(
      <NetworkVisualization evidence={{ ip_sharing_count: 5, device_velocity: 8 }} />
    );
    expect(screen.getByText('User')).toBeDefined();
    expect(screen.getByText('IP')).toBeDefined();
    expect(screen.getByText('Device')).toBeDefined();
    expect(container.querySelector('svg')).toBeDefined();
  });
});

describe('NetworkSignals Component', () => {
  it('renders all key signals', () => {
    render(<NetworkSignals signals={['IP_COLLUSION_BURST', 'DEVICE_SHARING_ANOMALY']} />);
    expect(screen.getByText('IP_COLLUSION_BURST')).toBeDefined();
    expect(screen.getByText('DEVICE_SHARING_ANOMALY')).toBeDefined();
  });

  it('returns null when signals are empty', () => {
    const { container } = render(<NetworkSignals signals={[]} />);
    expect(container.firstChild).toBeNull();
  });
});

describe('EvidencePanel Component', () => {
  it('renders formatted evidence JSON', () => {
    render(<EvidencePanel evidence={{ degree: 4, cluster_risk: 0.92 }} />);
    expect(screen.getByText(/Network & Behavioral Evidence/i)).toBeDefined();
    expect(screen.getByText(/cluster_risk/i)).toBeDefined();
  });
});

describe('ExplanationPanel Component', () => {
  it('renders text explanation', () => {
    render(<ExplanationPanel explanation="High velocity coordinated network ring detected." />);
    expect(screen.getByText(/AI Sentinel Investigation Summary/i)).toBeDefined();
    expect(screen.getByText(/High velocity coordinated network ring detected/i)).toBeDefined();
  });
});

describe('AuditPanel Component', () => {
  it('renders collapsible audit log', () => {
    render(<AuditPanel data={{ transaction_id: 'TX-999', risk_score: 95 }} />);
    const toggleBtn = screen.getByText(/Raw Decision Payload \(Audit Log\)/i);
    expect(toggleBtn).toBeDefined();
    expect(screen.queryByText(/TX-999/)).toBeNull();

    // Click to expand
    fireEvent.click(toggleBtn);
    expect(screen.getByText(/TX-999/)).toBeDefined();
  });
});

describe('ErrorAlert Component', () => {
  it('renders validation error title for 422', () => {
    render(<ErrorAlert status={422} message="Field missing: amount" />);
    expect(screen.getByText(/Validation Error \(422\)/i)).toBeDefined();
    expect(screen.getByText(/Field missing: amount/i)).toBeDefined();
  });
});

describe('EmptyState Component', () => {
  it('renders empty state instructions', () => {
    render(<EmptyState />);
    expect(screen.getByText(/Fraud‑Risk Intelligence Dashboard/i)).toBeDefined();
    expect(screen.getByText(/Analyze Transaction/i)).toBeDefined();
  });
});

describe('ResultPanel Component', () => {
  it('renders full decision details', () => {
    const mockResult = {
      transaction_id: 'tx_demo_ring_01',
      risk_score: 92.5,
      risk_level: 'HIGH',
      recommended_action: 'HOLD',
      model_probability: 0.925,
      confidence: 0.96,
      key_signals: ['RING_COORDINATION'],
      evidence: { ip_overlap: 12 },
      guardrail: 'Immediate block triggered by high-degree fraud cluster',
      explanation: 'Coordinated ring activity detected across multiple accounts.',
      engine_version: '1.0.0',
    };

    render(<ResultPanel result={mockResult} />);
    expect(screen.getByText(/Risk Assessment Decision/i)).toBeDefined();
    expect(screen.getByText(/tx_demo_ring_01/i)).toBeDefined();
    expect(screen.getByText(/Immediate block triggered/i)).toBeDefined();
    expect(screen.getByText(/Coordinated ring activity detected/i)).toBeDefined();
  });
});
