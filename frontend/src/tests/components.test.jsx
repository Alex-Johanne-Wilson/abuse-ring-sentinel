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

vi.mock('../services/api', () => ({
  getHealth: vi.fn(() => Promise.resolve({ data: { status: 'healthy' } })),
  getModelInfo: vi.fn(() =>
    Promise.resolve({
      data: {
        model: 'network_aware_xgboost',
        engine_version: '1.0',
        features: 55,
      },
    })
  ),
  scoreTransaction: vi.fn(() => Promise.resolve({ data: {} })),
}));

vi.mock('../utils/animations', () => ({
  animateStatusIndicator: vi.fn(),
  animateRiskScore: vi.fn((el, score) => {
    if (el) el.textContent = String(score);
  }),
  animateRiskGauge: vi.fn(),
  animatePanelIn: vi.fn(),
  animateNodePulse: vi.fn(),
  animateDataParticle: vi.fn(),
  animateLoadingSpinner: vi.fn(),
  animateStaggerIn: vi.fn(),
  animateEvidenceStagger: vi.fn(),
  createInvestigationTimeline: vi.fn(),
  animateSectionReveal: vi.fn(),
  animateNetworkBuild: vi.fn(),
  animateFieldUpdate: vi.fn(),
  animateLatency: vi.fn((el, val) => { if (el) el.textContent = val; }),
  animateTextReveal: vi.fn(),
  animateScanLine: vi.fn(),
  prefersReducedMotion: vi.fn(() => false),
  animate: vi.fn(),
}));

describe('Header Component', () => {
  it('renders title and subtitle', () => {
    render(<Header />);
    expect(screen.getAllByText(/ABUSE-RING/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/SENTINEL/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/Fraud Intelligence Console/i)).toBeDefined();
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
    expect(screen.getByText('HIGH')).toBeDefined();
    expect(screen.getByText('HOLD')).toBeDefined();
    expect(screen.getByLabelText(/Risk Level: HIGH/i)).toBeDefined();
    expect(screen.getByLabelText(/Action: HOLD/i)).toBeDefined();
  });

  it('renders low risk allow badges correctly', () => {
    render(<DecisionBanner riskLevel="LOW" action="ALLOW" />);
    expect(screen.getByText('LOW')).toBeDefined();
    expect(screen.getByText('ALLOW')).toBeDefined();
    expect(screen.getByLabelText(/Risk Level: LOW/i)).toBeDefined();
    expect(screen.getByLabelText(/Action: ALLOW/i)).toBeDefined();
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
      <NetworkVisualization evidence={{ ip_unique_users: 5, device_velocity_1h: 8 }} />
    );
    expect(screen.getByText('USER')).toBeDefined();
    expect(screen.getByText('IP')).toBeDefined();
    expect(screen.getByText('DEVICE')).toBeDefined();
    expect(container.querySelector('svg')).toBeDefined();
  });
});

describe('NetworkSignals Component', () => {
  it('renders all key signals', () => {
    render(<NetworkSignals signals={['IP collusion burst: 5 accounts', 'DEVICE_SHARING_ANOMALY: 3 users']} />);
    expect(screen.getByText(/IP collusion burst/i)).toBeDefined();
    expect(screen.getByText(/DEVICE_SHARING_ANOMALY/i)).toBeDefined();
  });

  it('returns null when signals are empty', () => {
    const { container } = render(<NetworkSignals signals={[]} />);
    expect(container.firstChild).toBeNull();
  });
});

describe('EvidencePanel Component', () => {
  it('renders formatted evidence JSON', () => {
    render(<EvidencePanel evidence={{ direct_peers_count: 4, neighbor_max_prior_risk: 0.92 }} />);
    expect(screen.getByText(/Network & Behavioral Evidence/i)).toBeDefined();
    fireEvent.click(screen.getByRole('button', { name: /Network/i }));
    expect(screen.getByText(/Neighbor Max Prior Risk/i)).toBeDefined();
  });
});

describe('ExplanationPanel Component', () => {
  it('renders text explanation', () => {
    render(<ExplanationPanel explanation="High velocity coordinated network ring detected." />);
    expect(screen.getByText(/AI Investigator Briefing/i)).toBeDefined();
    expect(screen.getByText(/High velocity coordinated network ring detected/i)).toBeDefined();
    expect(screen.getByText(/does not determine or alter/i)).toBeDefined();
  });
});

describe('AuditPanel Component', () => {
  it('renders collapsible audit log', () => {
    render(<AuditPanel data={{ transaction_id: 'TX-999', risk_score: 95 }} />);
    const toggleBtn = screen.getByText(/Raw Decision Payload \(Audit Log\)/i);
    expect(toggleBtn).toBeDefined();
    expect(screen.queryByText(/TX-999/)).toBeNull();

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
    expect(screen.getAllByText(/SENTINEL/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/READY/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/network-aware risk analysis/i)).toBeDefined();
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
      key_signals: ['RING_COORDINATION: active cluster'],
      evidence: { ip_unique_users: 12 },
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
