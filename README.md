# AI-Powered Abuse-Ring Sentinel — Fraud Risk Intelligence Platform

**Track 02: AI Risk Manager — Razorpay Buildathon**

An end-to-end, production-grade fraud risk scoring platform built to detect coordinated abuse rings, mule accounts, device clusters, and IP-collusion networks without falling for legitimate shared-infrastructure look-alikes.

---

## 🌟 Architecture Overview

```
                          ┌──────────────────────────┐
                          │   Transaction Request    │
                          └─────────────┬────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │    Point-in-Time Network & Baseline     │
                   │           Feature Engineering           │
                   └────────────────────┬────────────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │  Network-Aware XGBoost Classification   │
                   └────────────────────┬────────────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │    Deterministic Guardrail & Risk       │
                   │           Decision Engine               │
                   └────────────────────┬────────────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │ Structured Evidence & AI Grounded Layer │
                   └────────────────────┬────────────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │     FastAPI Real-Time Scoring API       │
                   └────────────────────┬────────────────────┘
                                        ▼
                   ┌─────────────────────────────────────────┐
                   │   React (Vite) Cyber-Intelligence UI    │
                   └─────────────────────────────────────────┘
```

---

## 🚀 Key Features

1. **Synthetic Data Engine with Zero-Leakage Guarantees**:
   - 25,000 realistic transactions with realistic diurnal cycles and log-normal amount distributions.
   - 6 distinct coordinated abuse-ring archetypes (Shared-Device, Shared-IP, Beneficiary Funnels, Burst Collusion, Multi-Hop Chains, Risky Expansion).
   - Legitimate shared-infrastructure look-alikes (family devices, corporate IPs, cyber café terminals, trusted utilities).

2. **Temporal Point-in-Time Network Feature Engineering**:
   - 55 total model features: 30 baseline transaction features + 25 dynamic graph features.
   - Zero future look-ahead leakage and zero label usage.

3. **Network-Aware XGBoost Model**:
   - Substantially outperforms transaction-only baseline models on coordinated fraud ring detection while maintaining ultra-low false positive rates on benign look-alikes.

4. **Deterministic Risk Decision Engine**:
   - Generates deterministic `risk_score` (0–100), `risk_level` (`LOW`, `MEDIUM`, `HIGH`), and `recommended_action` (`ALLOW`, `REVIEW`, `HOLD`).
   - High-degree cluster guardrails and velocity checks for strict auditability.

5. **Structured Evidence & Grounded AI Explanations**:
   - Deterministic evidence extraction and safe AI explanations with strict schema validation and tampering prevention.

6. **Cybersecurity Intelligence Dashboard**:
   - Real-time dark-mode interface built with React, Vite, and Tailwind CSS.
   - Animated SVG circular gauge for Sentinel Risk Scores.
   - Interactive topology graph (`User → Device → IP → Beneficiary → Merchant`) with ambient node pulses.
   - Comprehensive test suites with Vitest, Pytest, and JSDOM.

---

## 🛠️ Quick Start

### 1. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run full test suite
pytest -q

# Start FastAPI backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Backend endpoints:
- `GET http://localhost:8000/health`
- `GET http://localhost:8000/model-info`
- `POST http://localhost:8000/score`

---

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run frontend tests
npm test -- --run

# Run frontend dev server
npm run dev
```

Open `http://localhost:5173` in your browser to interact with preset demo scenarios.

---

## 🧪 Testing & Verification

- **Backend Pytest Suite**:
  ```bash
  pytest -q
  ```
  *18 passing tests covering Risk Engine, streaming features, guardrails, and LLM fallback handlers.*

- **Frontend Vitest Suite**:
  ```bash
  cd frontend && npm test -- --run
  ```
  *14 passing unit tests covering all UI components, gauges, and reduced-motion compliance.*

---

## 📁 Repository Structure

```
├── app/                        # FastAPI scoring service & schemas
│   ├── main.py
│   ├── schemas.py
│   └── services/
├── data/                       # Synthetic dataset & preprocessed features
├── frontend/                   # React + Vite + Tailwind dashboard
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── utils/
│   │   └── tests/
│   ├── package.json
│   └── vite.config.js
├── models/                     # Trained XGBoost models & metadata
├── network_builder.py          # Bipartite network graph construction
├── network_features.py         # Point-in-time streaming graph feature extraction
├── feature_engineering.py      # Transaction baseline feature engineering
├── risk_engine.py              # Deterministic risk engine & decision rules
├── risk_rules.py               # Deterministic rule definitions
├── risk_schema.py              # Pydantic schemas for risk evaluations
├── generator.py                # Synthetic payment generator
├── tests/                      # Integration and fallback test suites
└── README.md
```
