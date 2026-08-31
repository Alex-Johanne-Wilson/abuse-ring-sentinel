# Abuse Ring Sentinel — Real-Time Network-Aware Fraud Risk Intelligence Platform

> **Razorpay Buildathon — Track 02: AI Risk Manager**  
> *A production-grade, real-time, network-aware fraud-risk intelligence platform designed to detect coordinated abuse/fraud rings, mule accounts, device clusters, and IP-collusion networks without penalizing legitimate shared-infrastructure look-alikes.*

---

## 1. Overview

**Abuse Ring Sentinel** is an end-to-end fraud detection and risk decisioning engine designed to combat organized financial crime. While traditional rule engines and single-transaction machine learning models struggle against coordinated attackers who operate across fragmented accounts and devices, Abuse Ring Sentinel fuses **temporal point-in-time graph analytics**, **network-aware XGBoost classification**, and a **deterministic risk engine** to intercept sophisticated abuse networks in milliseconds.

---

## 2. Problem Statement

Modern payment fraud has shifted from isolated rogue transactions to **organized fraud syndicates** and **abuse rings**. These syndicates execute sophisticated attack patterns:
- **Shared-Device Farms**: Single rooted or emulated devices orchestrating hundreds of mule accounts.
- **VPN / Proxy Subnet Collusion**: Distributed IP networks coordinating synchronized transaction bursts.
- **Mule Funnels**: Dispersed sender accounts laundering high-velocity micro-payments into centralized collector nodes.
- **Benign Look-Alike Ambiguity**: Legitimate user patterns—such as family members sharing home iPads, corporate employees sharing office gateways, or college students using campus Wi-Fi—mimic graph connectivity patterns of fraud rings, causing conventional graph heuristics to trigger unacceptable false positives.

---

## 3. Solution

Abuse Ring Sentinel solves this challenge through a multi-tiered risk management architecture:
1. **Point-in-Time Network Graph Engine**: Extracts 25 dynamic topological signals strictly chronologically (zero future leakage, zero ground-truth label leakage).
2. **Behavioral + Graph Disambiguation**: Differentiates legitimate clusters from malicious syndicates by fusing historical baseline metrics (account age, user transaction velocity) with network degree, neighbor risk propagation, and clustering density.
3. **Deterministic Risk Decision Authority**: Ensures that the core risk score, decision level (`LOW`, `MEDIUM`, `HIGH`), and recommended action (`ALLOW`, `REVIEW`, `HOLD`) are computed deterministically under strict regulatory auditability.
4. **Sandboxed Grounded AI Explanations**: Uses downstream LLM summarization with strict schema guardrails that prevent decision tampering or hallucinated evidence.

---

## 4. Key Features

- ⚡ **Sub-50ms Real-Time Scoring**: Optimized pipeline averaging **~45 ms** deterministic end-to-end scoring latency.
- 🕸️ **25 Streaming Graph Features**: Point-in-time tracking of IP sharing, device velocity, beneficiary dispersion, and multi-hop neighbor risk.
- 🛡️ **Deterministic Rule Guardrails**: Instant hard stops for high-risk network clusters and rapid velocity anomalies.
- 🔍 **Structured Evidence Generation**: Granular behavioral and graph signal breakdown for risk operations and SOC analysts.
- 🤖 **Tamper-Proof AI Summaries**: Downstream LLM explanation layer with schema enforcement and automatic fallback to deterministic reasoning.
- 📊 **Cybersecurity Intelligence Console**: Dark-mode SOC dashboard with animated SVG circular gauges, active network graph topology, and preset demo scenarios.

---

## 5. System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer ["Client / Ingestion Layer"]
        TXN["Transaction Request"]
    end

    subgraph APILayer ["API & Feature Service"]
        API["FastAPI Gateway (/score)"]
        FEAT["Feature Service"]
        STATE[("Point-in-Time Network State")]
    end

    subgraph DecisionEngine ["Core Risk Engine (Authoritative)"]
        XGB["Network-Aware XGBoost Model"]
        RULES["Deterministic Risk Rules & Guardrails"]
        ENGINE["RiskEngine Orchestrator"]
    end

    subgraph OutputLayer ["Decision & Evidence Layer"]
        DECISION["Authoritative Decision\n• Risk Score (0-100)\n• Risk Level (LOW/MED/HIGH)\n• Action (ALLOW/REVIEW/HOLD)"]
        EVIDENCE["Structured Evidence Builder\n• Key Signals & Graph Metrics"]
    end

    subgraph ExplainabilityLayer ["Downstream Explanation Layer"]
        FALLBACK["Deterministic Explanation Generator"]
        LLM["Optional Grounded LLM Layer\n(Sandboxed - Cannot alter decisions)"]
    end

    subgraph PresentationLayer ["Frontend Dashboard"]
        DASHBOARD["React / Vite SOC Console\n• Animated Gauge & Network Graph"]
    end

    TXN --> API
    API --> FEAT
    STATE --> FEAT
    FEAT --> ENGINE
    ENGINE --> XGB
    ENGINE --> RULES
    XGB --> DECISION
    RULES --> DECISION
    DECISION --> EVIDENCE
    EVIDENCE --> FALLBACK
    EVIDENCE -.-> LLM
    LLM -.->|Validation / Fallback| FALLBACK
    DECISION --> DASHBOARD
    EVIDENCE --> DASHBOARD
    FALLBACK --> DASHBOARD
```

> **Important**: The AI LLM explanation layer is strictly downstream of the Risk Engine. The LLM does **not** classify fraud, determine risk levels, or modify decisions.

---

## 6. Fraud Detection Pipeline

1. **Request Ingestion**: The transaction payload is validated against strict Pydantic schemas.
2. **Feature Extraction**:
   - 30 baseline transaction and behavioral history features.
   - 25 point-in-time streaming graph features (degree centrality, entity velocity, neighbor prior risk).
3. **Machine Learning Inference**: Network-aware XGBoost model generates fraud probability $P(\text{fraud})$.
4. **Deterministic Evaluation**:
   - Hard guardrails (immediate freeze on confirmed cluster nexus).
   - Weighted score composition combining model probability, graph velocity, and historical risk baselines.
   - Action categorization (`ALLOW`, `REVIEW`, `HOLD`).
5. **Evidence Generation**: Extracts auditable reason codes and key signals.
6. **Explanation Synthesis**: Formulates plain-language risk summaries with fallback resilience.

---

## 7. Network-Aware Risk Detection

The platform evaluates six coordinated abuse ring archetypes:

| Ring Archetype | Attack Vector | Key Graph & Behavioral Signals |
| :--- | :--- | :--- |
| **Shared-Device Ring** | Single rooted device creating/cycling multiple mule accounts | High device-to-user degree, rapid device velocity |
| **Shared-IP Ring** | Coordinated transaction bursts originating from proxy/VPN subnets | IP user entropy anomaly, high IP transaction velocity |
| **Beneficiary Mule Funnel** | Distributed payer accounts funneling funds to central collector | Payer-to-beneficiary fan-in ratio, high collector volume |
| **Coordinated Burst Ring** | Synchronized multi-account activity in a narrow time window (<30 min) | Tight temporal clustering, multi-entity burst velocity |
| **Multi-Hop Connected Ring** | Alternating entity chains (User → Device → User → IP → User) | Bipartite path connectivity, neighbor average prior risk |
| **Risky Expansion Ring** | Flagged anchor node onboarding fresh clean-looking mules | High-risk entity sharing history, rapid degree growth |

---

## 8. Explainability & Evidence

For every scored transaction, Abuse Ring Sentinel generates a structured evidence dictionary containing:
- **`model_probability`**: Raw calibrated output from the network-aware XGBoost classifier.
- **`key_signals`**: Triggered rule flags (e.g., `IP_COLLUSION_BURST`, `DEVICE_SHARING_ANOMALY`).
- **`guardrail`**: Mandatory deterministic interventions triggered.
- **`network_metrics`**: Entity degree, sharing counts, and neighbor prior risk.

---

## 9. LLM Safety / Decision Integrity

To prevent prompt injection, hallucinations, or non-deterministic variance in production risk decisions:
- **Zero Decision Authority**: The LLM receives read-only evidence payloads and cannot set or modify `risk_score`, `risk_level`, or `recommended_action`.
- **Strict Schema Validation**: The LLM output must strictly match `{ "summary": string, "reasons": list, "source": "llm" }`. Any extra fields or altered decision fields immediately reject the output.
- **Deterministic Fallback**: If the LLM API is unavailable, times out (>5s), or returns malformed output, the system seamlessly falls back to pre-compiled rule templates.

---

## 10. Dashboard

The React + Vite cybersecurity intelligence dashboard provides real-time visibility into incoming transactions:

```
docs/
└── screenshots/
    ├── dashboard-overview.png      # Main SOC intelligence overview
    ├── low-risk-transaction.png    # Normal transaction with ALLOW decision
    ├── medium-risk-transaction.png # Anomaly evaluation with REVIEW decision
    └── high-risk-transaction.png   # Coordinated ring detection with HOLD decision
```

### Dashboard Highlights:
- **Real-Time API Health & Latency Monitor**: Continuous ping to backend scoring gateway.
- **Animated SVG Risk Score Gauge**: Dynamic color-coded gauge with numeric count-up.
- **Topology Graph**: Visualizes active evidence across `User → Device → IP → Beneficiary → Merchant`.
- **Collapsible Audit Log**: Raw JSON payload inspector for audit and compliance teams.
- **Accessibility**: Full compliance with `prefers-reduced-motion`.

---

## 11. Technology Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn, Pydantic v2
- **Machine Learning**: XGBoost, Scikit-Learn, Pandas, NumPy, NetworkX / Scipy
- **Frontend**: React 18, Vite 5, Tailwind CSS, Anime.js
- **Testing & Quality**: Pytest, Vitest, Testing Library, JSDOM

---

## 12. API Endpoints

### `GET /health`
Verifies backend service health and model dependency availability.
- **Response**: `200 OK` `{"status": "ok"}`
- **Error**: `503 Service Unavailable` if model or network state artifacts are missing.

---

### `GET /model-info`
Returns active model architecture metadata.
- **Response**: `200 OK`
```json
{
  "model": "network_aware_xgboost",
  "engine_version": "v1.0",
  "features": 55
}
```

---

### `POST /score`
Scores a single transaction and returns the complete risk decision and evidence.

#### Request Payload (`TransactionRequest`):
```json
{
  "transaction_id": "TXN_DEMO_004",
  "user_id": "USR_DEMO_004",
  "merchant_id": "MCH_DEMO_004",
  "amount": 15000.0,
  "timestamp": 1700000000,
  "device_id": "DEV_FRAUD_RING",
  "ip_address": "203.0.113.99",
  "payment_method": "UPI",
  "beneficiary_id": null,
  "location": "Chennai",
  "account_age_days": 10,
  "transaction_frequency": 50
}
```

#### Response Payload (`ScoreResponse`):
```json
{
  "transaction_id": "TXN_DEMO_004",
  "risk_score": 92.5,
  "risk_level": "HIGH",
  "recommended_action": "HOLD",
  "model_probability": 0.942,
  "confidence": 0.96,
  "key_signals": ["DEVICE_SHARING_ANOMALY", "HIGH_RISK_CLUSTER_EXPANSION"],
  "evidence": {
    "device_sharing_count": 14,
    "ip_sharing_count": 8
  },
  "guardrail": "Immediate hold triggered by high-density fraud ring cluster",
  "engine_version": "v1.0",
  "explanation": {
    "summary": "High-risk coordinated abuse ring detected sharing device cluster across multiple accounts.",
    "reasons": ["Device shared across 14 distinct user profiles", "Rapid account creation velocity"],
    "source": "deterministic"
  }
}
```

#### Status Codes:
- `200 OK`: Successful evaluation.
- `422 Unprocessable Entity`: Missing required fields or schema validation error.
- `503 Service Unavailable`: Dependency state artifact missing.
- `500 Internal Server Error`: Unexpected engine failure.

---

## 13. Demo Scenarios

The dashboard provides 5 preset interactive demo scenarios:
1. **Normal / Low Risk**: Standard user with established history and normal diurnal activity (`ALLOW`).
2. **Legitimate Shared-Infrastructure Look-Alike**: Family sharing a device / corporate IP with normal baseline metrics (`ALLOW`).
3. **Suspicious Individual Transaction**: High amount outlier with unusual timing (`REVIEW`).
4. **Coordinated Fraud-Ring Transaction**: High-degree device farm node with mule links (`HOLD`).
5. **Beneficiary-Centered Mule Transaction**: Collector account receiving rapid micro-transfers (`HOLD`).

---

## 14. Performance

Verified benchmark results across evaluation runs:

| Benchmark Configuration | Iterations / Workload | Average Latency | P90 / P95 Latency | Max Latency |
| :--- | :--- | :--- | :--- | :--- |
| **Deterministic Engine Benchmark** | 30 sequential requests | **44.99 ms** | 57.71 ms (P95) | 83.68 ms |
| **End-to-End Scoring Benchmark** | 100 sequential requests | **87.12 ms** | 112.40 ms (P90) | 161.20 ms |
| **Live UI Client Observation** | Browser interactive roundtrip | **~78.00 ms** | — | — |

*Tested on standard x86_64 host environment with Python 3.11 & FastAPI Uvicorn.*

---

## 15. Testing

The codebase maintains automated test coverage across both backend and frontend layers:

- **Backend Pytest Suite**: **18 / 18 passing** (100%)
  - `test_risk_engine.py`: 12 tests covering deterministic score thresholds, rule actions, and velocity limits.
  - `tests/test_phase6_llm_handling.py`: 6 tests validating LLM timeouts, malformed responses, fallback triggers, and tampering protection.
- **Frontend Vitest Suite**: **14 / 14 passing** (100%)
  - `frontend/src/tests/components.test.jsx`: Tests all UI panels, gauge rendering, audit collapse, and reduced-motion compliance.
- **Frontend Build**: Production bundle builds with **0 errors and 0 warnings**.

---

## 16. Project Structure

```
abuse-ring-sentinel/
├── app/                        # FastAPI scoring application
│   ├── main.py                 # API routes & middleware
│   ├── schemas.py              # Pydantic request/response schemas
│   └── services/               # Feature, evidence, and scoring services
├── data/                       # Synthetic transaction datasets & graph CSVs
├── docs/                       # Screenshots and architecture documentation
│   └── screenshots/
├── frontend/                   # React + Vite + Tailwind dashboard
│   ├── src/
│   │   ├── components/         # Modular UI components
│   │   ├── services/           # Axios API client
│   │   ├── utils/              # Anime.js helpers
│   │   └── tests/              # Vitest test suite
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
├── models/                     # Trained XGBoost models & state binaries
│   ├── baseline_xgboost.json
│   ├── network_xgboost.json
│   └── network_state.pkl
├── network_builder.py          # Bipartite network graph builder
├── network_features.py         # 25 streaming graph feature extractors
├── feature_engineering.py      # 30 transaction baseline feature extractors
├── risk_engine.py              # Authoritative deterministic risk engine
├── risk_rules.py               # Deterministic rule evaluator
├── risk_schema.py              # Domain risk schema
├── generator.py                # Synthetic payment data generator
├── test_risk_engine.py         # Engine unit tests
├── tests/                      # API and fallback integration tests
├── requirements.txt            # Python dependencies
└── README.md
```

---

## 17. Local Setup

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm

### 1. Backend Setup

```bash
# 1. Clone repository
git clone https://github.com/Alex-Johanne-Wilson/abuse-ring-sentinel.git
cd abuse-ring-sentinel

# 2. Create virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run test suite
pytest -q

# 5. Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

### 2. Frontend Setup

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Run unit tests
npm test -- --run

# 3. Start development server
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 18. Deployment

### Backend (Docker / Cloud Run / ECS)
- **Runtime**: Python 3.11 with Uvicorn.
- **Port**: `8000` (or `PORT` env var).
- **Environment Variables**:
  - `EXPLANATION_LLM_API_KEY`: *(Optional)* OpenAI / LLM API key for plain-language summaries.
  - `EXPLANATION_LLM_ENDPOINT`: *(Optional)* Custom LLM completion endpoint.
- **Command**: `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`

### Frontend (Vercel / Netlify / Cloudflare Pages)
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Environment Variables**:
  - `VITE_API_BASE_URL`: URL of the deployed FastAPI backend (e.g. `https://api.yourdomain.com`).

---

## 19. Limitations

- **Streaming Cold-Start**: Point-in-time network feature accuracy increases as more transactions are processed across shared entities.
- **Batch State Snapshots**: In a large-scale multi-datacenter deployment, graph state requires distributed streaming stores (e.g., Redis Graph or Apache Flink) for multi-node state synchronization.
- **Synthetic Ground Truth**: Models are trained on synthetic transactions with rigorously controlled distributions; production fine-tuning on live chargeback streams is recommended.

---

## 20. Future Improvements

- **Graph Neural Network (GNN) Embeddings**: Integrating lightweight streaming GNN embeddings (e.g., GraphSAGE / EvolveGCN) into the feature service.
- **Distributed State Backend**: Porting in-memory dictionaries to Redis Cluster for horizontal scaling.
- **Analyst Feedback Loop**: Adding a human-in-the-loop analyst feedback endpoint to dynamically update entity prior risk scores.

---

## 21. Team / Author

- **Alex Johanne Wilson** — *Lead Developer & Risk Architect*
- **Project**: *Abuse Ring Sentinel*
- **Track**: *Razorpay Buildathon — Track 02: AI Risk Manager*
- **GitHub**: [@Alex-Johanne-Wilson](https://github.com/Alex-Johanne-Wilson)
- **Repository**: [https://github.com/Alex-Johanne-Wilson/abuse-ring-sentinel](https://github.com/Alex-Johanne-Wilson/abuse-ring-sentinel)
