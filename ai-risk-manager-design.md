# AI Risk Manager — Razorpay Buildathon Design Doc

## Part A — Critical Evaluation of the Problem

### A1. Is coordinated fraud-ring detection a strong interpretation of "AI Risk Manager"?

Partially. It's a **legitimate and differentiated** angle — most hackathon teams will submit a single-transaction fraud classifier, so a network-aware system stands out. But the full version you've described (graph DB + GNN + multi-agent LLM reasoning + streaming) is **over-scoped for a buildathon** and carries real technical risk that has nothing to do with whether the underlying idea is good.

The core idea is sound. The proposed *implementation depth* is not.

### A2. Biggest weaknesses of the idea as stated

1. **Ground truth for "rings" is fuzzy.** Fraud/not-fraud on a transaction is a clean binary label. "Is this cluster of 7 accounts a fraud ring?" is not — it depends on what fraction of the cluster is actually malicious, whether the shared attribute (device/IP) is causal or coincidental, and how you define a "correctly detected ring" for scoring purposes (exact match? overlap threshold? any true positive inside it?). If this isn't nailed down early, your recall/precision numbers for ring detection will be arguable in front of judges.
2. **Graph density in synthetic data is unrealistic by construction.** To make fraud rings *detectable*, you have to inject shared devices/IPs/beneficiaries. But real payment graphs are sparse and shared attributes are common among *legitimate* users too (NAT IPs, shared family devices, corporate accounts, cyber cafés). If you don't also inject "benign look-alike clusters," your model will trivially learn "shared device = fraud," which is not real fraud detection — it's a lookup table wearing a graph costume.
3. **GNNs need scale and time you won't have.** Graph neural nets shine when you have large graphs and enough labeled examples to let representation learning beat hand-built features. A hackathon synthetic dataset (thousands to low hundred-thousands of transactions) with rule-injected fraud patterns is exactly the regime where a GNN's main outputs — learned embeddings — will simply rediscover the hand-crafted rules you injected, at a large cost in training time and debugging risk, and often will *underperform* simple graph statistics (degree, shared-entity counts, connected components).
4. **Neo4j adds ops overhead, not capability, at this scale.** For an MVP with a synthetic dataset that fits in memory, a graph database is solving a scaling problem you don't have yet. The actual computation you need — connected components, community detection, shortest paths — is trivially done in `networkx`/`igraph` in Python without a separate service, a separate query language, or deployment risk two days before a demo.
5. **Real-time + graph + LLM in one online path is a reliability trap.** If the graph query, the ML model, and the LLM explanation call are all synchronous parts of the decision path, a slow or failing LLM call can block a payment decision — which is exactly backwards for a risk system. This needs architectural separation (see Part C), which the naive version of your workflow doesn't have.
6. **"Explain why using evidence" is easy to say, hard to guarantee.** If the LLM sees raw features and is asked to "explain," it will hallucinate plausible-sounding but false reasons unless you constrain it hard to only rephrase structured evidence you've already computed. This needs an explicit design (Part H), not just a system prompt asking it to be honest.

### A3. What would make this too complex for a student buildathon

- A live graph database (Neo4j) with a separate driver/service layer.
- A trained GNN (GraphSAGE/GAT) — training pipeline, hyperparameter tuning, embedding evaluation.
- Real-time streaming infra (Kafka/Flink) — total non-starter for a demo; you have no real-time data source anyway.
- Multi-agent LLM "investigator" workflows that autonomously chain tool calls.
- Building fraud detection for many unrelated fraud types (card testing, account takeover, chargeback fraud, promo abuse) instead of going deep on one coherent story.

Any one of these, alone, is a reasonable stretch goal. Attempting several together is how teams end up on stage with a broken demo.

### A4. Unrealistic assumptions in the current framing

- That shared device/IP/beneficiary is a strong *standalone* fraud signal (it's a **contributing** signal, not a verdict — real risk systems always combine it with behavioral and transactional signals).
- That you can build a dataset where fraud is realistically subtle *and* have a GNN successfully learn from it in the available time. These two goals conflict: subtle fraud needs either a lot of data or strong inductive bias (hand-crafted graph features), not raw representation learning.
- That "fraud-ring detection accuracy" is a single clean metric you can report the way you'd report F1 on a classifier. It needs a precise operational definition before you can measure it at all.
- That Razorpay judges will reward architectural sophistication over correctness and interpretability. In fraud/risk products, **explainability and controllable false-positive rate** are the actual product value, not model exotica.

### A5. Simpler alternatives that would score competitively

| Alternative | Pros | Cons |
|---|---|---|
| **Pure transaction-level classifier** (XGBoost + SHAP) | Very feasible, clean metrics, fast to build | Ignores the network angle entirely — doesn't differentiate you, and drops the most interesting part of your original idea |
| **Rule engine + ML hybrid, no graph** | Simple, explainable, fast | Feels like a generic fraud-scoring demo; every team will have something like this |
| **Full GNN + Neo4j + multi-agent system** | Sounds impressive on paper | High implementation risk, likely to be incomplete or broken at demo time, hardest to explain to judges in 5 minutes |
| **Network-aware risk engine using graph heuristics + community detection (not GNN), no graph DB** | Keeps the differentiated "connected fraud" story, low implementation risk, clean measurable metrics, explainable, buildable in the time available | Less "cutting-edge ML" on paper — but that's the correct trade for a 5-minute demo |

### A6. Recommendation

**Build the network-aware risk engine: transaction-level ML + lightweight graph analysis (shared-entity graph + connected components/Louvain community detection) + an LLM used strictly as an evidence-grounded explanation layer.** Keep your original vision, cut the parts that are technical risk without proportional demo value: no Neo4j, no GNN, no streaming, no multi-agent LLM.

This is not "the safe boring version" — it is still a network-based fraud-ring detector, which is the differentiated part of your idea. It's just implemented with methods that are fast to build, easy to validate, and easy to explain to judges, instead of methods that are fast to *name* but slow and risky to build.

### A7. Why this is genuinely valuable to Razorpay

Individual-transaction fraud scoring is already commodity technology — every PSP has one. What actually costs payment companies money and reputation is **coordinated abuse**: mule account networks, promo/referral abuse rings, structured transaction laundering, and collusive merchant-buyer fraud — all cases where each transaction looks unremarkable alone but the network structure gives it away. A working, evaluated, explainable version of that — even a scoped-down one — demonstrates you understand the real gap in payment risk systems, not just that you can call `xgboost.fit()`.

---

## Part B — Recommended Problem Definition

**"Network-Aware Transaction Risk Engine"**: a system that scores each incoming transaction using (1) transaction-level anomaly/classification signals, (2) the account's individual risk history, and (3) graph-derived signals about the entities (device, IP, beneficiary, payment instrument) it's connected to — surfacing and scoring **connected clusters of accounts** as a first-class output, not just flagging isolated transactions. Every decision is explained with evidence pulled directly from the graph and features that produced it, and every decision is logged to an auditable trail.

---

## Part C — System Architecture

### Online / Real-Time Path (synchronous, must respond in milliseconds–low seconds)

```
Transaction arrives
   → Feature Service (looks up account history, computes rolling features)
   → Transaction Risk Model (XGBoost classifier + Isolation Forest anomaly score)
   → Graph Signal Lookup (precomputed graph features for this account/device/IP, read from a fast store — NOT live graph computation)
   → Risk Fusion / Scoring Engine (combines the above into one score)
   → Decision Engine (score → ALLOW / REVIEW / HOLD, via thresholds)
   → Audit Log write (always happens, synchronously, before responding)
   → Response returned to caller
```

Only fast, precomputed lookups are in this path. **No graph traversal, no LLM call, no model training happens synchronously.**

### Offline / Batch / Async Path

```
Synthetic Data Generator → raw transaction + entity dataset
   → Feature Engineering pipeline → training feature tables
   → Graph Builder (networkx) → shared-entity graph → connected components / Louvain communities → per-account graph features (cluster id, cluster size, cluster risk density, degree, shared-beneficiary count, etc.)
   → Graph Feature Store (a simple Postgres table, refreshed periodically — this is what the online path reads from)
   → Model Training (train/val split) → Transaction Risk Model
   → Threshold Tuning (on validation set only)
   → Held-out Test Evaluation → metrics report
```

The LLM explanation call is triggered **after** a decision is made (for REVIEW/HOLD cases, or on demand in the dashboard) — it is asynchronous relative to the decision and never blocks it.

**Sync vs async, explicitly:**
- Synchronous: feature lookup → model scoring → risk fusion → decision → audit write. All in-process, all fast.
- Asynchronous: graph rebuild (batch job, e.g. every N minutes or on-demand for the demo), LLM explanation generation, dashboard refresh, retraining.

This separation is what makes the "LLM down ≠ risk engine down" guarantee in Part I actually true architecturally, not just as a claim.

---

## Part D — End-to-End Workflow

1. Transaction hits the API (`POST /score-transaction`) with `user_id, device_id, ip, beneficiary_id, amount, timestamp, payment_method, ...`.
2. **Feature Service** pulls the user's historical stats (avg amount, transaction frequency, account age, prior flags) from Postgres and computes real-time-derived features (e.g., time since last transaction, deviation from user's average amount).
3. **Transaction Risk Model** scores the transaction: `p_fraud` from XGBoost, plus an `anomaly_score` from Isolation Forest on behavioral features. These are independent signals — one is supervised (learned from labels), one is unsupervised (catches novel patterns the classifier wasn't trained on).
4. **Graph Signal Lookup**: the system looks up precomputed graph features for this user/device/IP/beneficiary — cluster ID, cluster size, how many other accounts in the same cluster were previously flagged, how many transactions inside the cluster went to the same beneficiary, and how recently the cluster formed.
5. **Risk Fusion Engine** combines transaction score + anomaly score + graph score + historical risk into a single 0–100 risk score using a transparent weighted formula (Part G) — not a black-box combiner, so it stays explainable and tunable.
6. **Decision Engine** maps the score to ALLOW / REVIEW / HOLD via thresholds selected on the validation set (Part G).
7. **Audit Log** is written synchronously: full snapshot of inputs, individual sub-scores, final score, decision, model version, timestamp.
8. For REVIEW/HOLD transactions, an **async job** calls the LLM to generate a natural-language explanation from the structured evidence bundle already computed in step 3–5 — never from raw data, and never able to introduce facts not present in that bundle.
9. The dashboard displays the transaction, its score breakdown, the connected-account subgraph, the LLM explanation, and the recommended action, and lets a (simulated) reviewer confirm/override — which becomes new labeled feedback data.

---

## Part E — AI / ML Components

| Component | Why needed | Input | Output | Notes |
|---|---|---|---|---|
| **XGBoost classifier** | Best interpretable, fast, strong-baseline choice for tabular fraud data with labels; handles mixed numeric/categorical features well, gives feature importances/SHAP for free | Transaction + account features | `p_fraud` (0–1) | This is your primary supervised signal |
| **Isolation Forest (or simple statistical z-score rules)** | Catches novel fraud patterns not well represented in your (necessarily limited) synthetic fraud labels — an unsupervised safety net | Behavioral/velocity features | `anomaly_score` | Cheap, no labels needed, easy to explain ("this deviates from normal behavior") |
| **Connected Components / Louvain community detection** (via `networkx`/`python-louvain`) | This *is* your fraud-ring detector — groups accounts sharing devices/IPs/beneficiaries/instruments into clusters | Shared-entity graph edges | Cluster ID per account, cluster size, cluster density | No GNN needed — these are exact, deterministic, fully explainable algorithms |
| **Graph feature extraction** (degree, cluster fraud-rate, shared-beneficiary count, cluster formation recency) | Turns raw graph structure into numeric features the risk fusion engine and the classifier can use | Graph + labels | Per-account/per-cluster numeric features | This is where most of the "network intelligence" value actually lives — not in a learned embedding |
| **Risk Fusion (weighted scoring function)** | Combines heterogeneous signals into one interpretable score | `p_fraud`, `anomaly_score`, graph features, historical risk | 0–100 risk score | Deliberately not another ML model — a black-box-on-top-of-black-boxes is unauditable and a bad idea for a risk product |
| **LLM (explanation layer only)** | Turns structured evidence into a readable analyst-style explanation | The evidence JSON bundle already computed by the pipeline (never raw uncomputed data) | Natural-language explanation text, validated against the evidence it was given | Not a decision-maker, not a feature extractor, not a fraud detector |

**Where GNNs/graph embeddings are NOT necessary:** Your fraud-ring "detection" problem is really a clustering/community-detection problem on a graph you can construct explicitly. GNNs earn their complexity when you need to predict on unseen graph structure at scale, or need to combine graph structure with rich node features in ways hand-crafted features can't capture — neither is true for an MVP running on a synthetic dataset with a handful of relationship types. Mention GNNs explicitly in your pitch as an "advanced version we considered and deliberately deferred because it wouldn't improve demo-time interpretability or accuracy at this scale" — that's a stronger signal of engineering judgment than actually building one badly.

**Where the LLM should NOT be used:** deciding ALLOW/REVIEW/HOLD, computing risk scores, detecting fraud rings, inventing evidence, or being in the synchronous critical path of a payment decision. If it's down, decisions must still happen correctly.

---

## Part F — Fraud Graph Design

**Nodes:** User/Account, Device, IP Address, Payment Instrument, Beneficiary, Merchant, Transaction (optional — can also model transactions as edges).

**Edges (undirected "shares" edges for entity graph, directed for transaction flow):**
- `User —USES→ Device`
- `User —USES→ IP`
- `User —USES→ PaymentInstrument`
- `User —PAYS→ Beneficiary`
- `User —TRANSACTS_WITH→ Merchant`

**Edge attributes:** first-seen timestamp, last-seen timestamp, transaction count on this edge, total value on this edge, whether either endpoint has ever been flagged.

**Building the shared-entity graph for ring detection:** don't run community detection on the raw bipartite user↔attribute graph directly — project it into a **user-to-user graph** where an edge exists if two users share a device, IP, payment instrument, or beneficiary, weighted by how many attributes they share and how suspicious those shares are (e.g., two users sharing a home Wi-Fi IP is weak; two users sharing a device *and* a beneficiary *and* transacting within minutes of each other is strong). This weighting is what prevents "family sharing a router" from looking identical to "fraud ring sharing a device farm."

**Historical relationships:** edges are never deleted, only aggregated — an edge accumulates transaction count/value over time, and its "recency" (last-seen) is a feature. Old, thin, low-value shared connections should contribute less to risk than fresh, dense, high-value ones.

**Detecting suspicious subgraphs:** run connected components to find candidate clusters, then Louvain (or just component-size + internal-edge-density thresholds) to split apart clusters that are too large/loose to be a coherent ring. Score each cluster by: size, internal transaction density, fraction of members previously flagged, and beneficiary concentration (many accounts funneling to one beneficiary is the classic mule-network signature).

**How graph signals influence transaction risk:** a transaction from an account in a high-risk cluster gets a graph-risk-score contribution *even if the transaction itself looks individually unremarkable* — this is the entire point of the system and the part a pure transaction classifier structurally cannot do.

**Is Neo4j necessary?** No, not for the MVP. Your synthetic dataset will comfortably fit in memory; `networkx` (or `igraph` for speed) does connected components and Louvain in milliseconds to seconds at this scale, requires no separate service, no query language to learn under time pressure, and no additional failure mode. Store the *computed* per-account/per-cluster graph features in a normal Postgres table that your online path reads from. If you want a stretch/advanced-tier line item to mention to judges, "productionizing the graph store in Neo4j for larger-scale incremental updates" is a fine thing to say you'd do *next*, but building it now is time spent on infrastructure instead of on the risk logic itself.

---

## Part G — Risk Scoring

**Design principle:** transparent, weighted, and tunable — not a second opaque model on top of your first model.

```
risk_score = clip(
    w1 * p_fraud_model            (0-100 scaled)
  + w2 * anomaly_score            (0-100 scaled)
  + w3 * graph_cluster_risk       (0-100 scaled)
  + w4 * account_historical_risk  (0-100 scaled)
  , 0, 100
)
```

Suggested starting weights (tune on validation set): `w1=0.35, w2=0.15, w3=0.35, w4=0.15` — graph signal weighted comparably to the transaction model, because that's the differentiator you're demonstrating.

**Mapping to action:**
- `score < 40` → **ALLOW**
- `40 ≤ score < 75` → **REVIEW**
- `score ≥ 75` → **HOLD**

**Threshold selection without leakage:** thresholds (the cut points above, and the model's own decision threshold if using `p_fraud > t`) are selected **only** by sweeping values against the **validation set** and picking the point that hits your target trade-off (e.g., maximize F1, or fix false-positive rate ≤ X% and maximize recall). The held-out test set is touched exactly once, at the end, purely to report final numbers — never to pick a threshold, never to pick a feature, never to pick a weight. Write this down as a rule your team commits to before you look at the test set at all; it's the single easiest thing to accidentally violate under deadline pressure.

---

## Part H — AI Explanation Layer

**Design constraint: the LLM only rephrases evidence you've already computed. It never computes evidence itself.**

**Structured input passed to the LLM (JSON, generated entirely by your pipeline before the LLM is called):**

```json
{
  "transaction_id": "TXN-8213",
  "risk_score": 92,
  "recommended_action": "HOLD",
  "score_breakdown": {"transaction_model": 78, "anomaly": 65, "graph_cluster": 95, "historical": 40},
  "evidence": [
    {"type": "shared_device", "detail": "7 accounts linked via device D-4471"},
    {"type": "shared_beneficiary", "detail": "5 of those accounts paid beneficiary B-9021"},
    {"type": "velocity", "detail": "transaction velocity increased 6x in last 30 minutes"},
    {"type": "prior_flags", "detail": "3 connected accounts previously flagged"}
  ]
}
```

**Prompting approach:** system prompt instructs the model to produce a short analyst-style write-up using *only* the fields in `evidence` and `score_breakdown` — explicitly forbidden from adding numbers, entities, or claims not present in the JSON. Ask for output in a fixed format (score, action, bullet evidence, one-line summary).

**Output validation:** after generation, run a simple programmatic check — extract any numbers/entity IDs mentioned in the LLM's text and verify each one appears in the input evidence bundle; if the LLM introduces an unverified number or ID, discard the LLM output and fall back to a templated (non-LLM) rendering of the same evidence bundle. This guarantees the explanation shown to a judge or reviewer is never hallucinated, even in the worst case.

---

## Part I — Failure Handling

| Failure | Behavior |
|---|---|
| Graph data unavailable | Fall back to transaction-model + anomaly score only; flag the decision as "graph-degraded" in the audit log; bias slightly toward REVIEW over ALLOW at score boundaries |
| ML model fails/errors | Fall back to a simple rule-based score (e.g., velocity + amount deviation rules); never allow a transaction to bypass scoring entirely |
| Missing input field | Impute with account historical average where sensible (e.g., missing device_id → treat as "unknown device," which itself is a mild risk signal) |
| LLM/explanation service unavailable | **Risk decision proceeds normally and immediately.** Explanation falls back to the templated evidence rendering (no natural language, just the structured bullets) — this is explicitly the point of separating explanation from decision |
| Signals disagree (e.g., graph says high risk, transaction model says low) | Take the max of the two sub-scores rather than the average, since either signal alone is sufficient grounds for review, and log the disagreement explicitly for the audit trail |
| Low confidence overall | Default to REVIEW rather than ALLOW or HOLD — never resolve uncertainty toward an irreversible auto-block, and never resolve it toward silently allowing a payment either |
| Downstream service timeout | Fixed timeout (e.g., 200ms) on the graph feature lookup; if it doesn't return in time, proceed without it and mark "graph-degraded" as above — the decision engine never blocks on a slow dependency |

**Key distinction:** a *risk decision failure* is a bug you must prevent at all costs (a transaction that fails to get scored is far worse than one that gets a slightly degraded score). An *explanation failure* is cosmetic — degrade gracefully to structured evidence text and move on.

---

## Part J — Synthetic Data & Evaluation Pipeline

1. **Legitimate behavior generator**: simulate N base users each with a stable behavioral profile (typical amount range, typical merchant categories, typical device/IP, typical frequency) and generate transactions with realistic noise (weekday/weekend patterns, occasional new device, occasional travel/new IP).
2. **Individual fraud injection**: for a subset of transactions, inject known individual fraud patterns — sudden large amount, brand-new device + brand-new beneficiary + late-night timing, rapid-fire velocity bursts, round/structured amounts just under reporting thresholds.
3. **Ring injection**: create K clusters of M synthetic "mule" accounts each. Within a cluster, share a subset of devices/IPs/beneficiaries (not all — vary the overlap so rings aren't identical to each other), and generate a burst of coordinated transactions among them over a short window. Vary cluster size, density, and "quietness" (some rings transact slowly to stay under velocity-based detection) so the task isn't trivial.
4. **Benign look-alike clusters (important, and easy to skip under time pressure)**: also generate legitimate clusters that share attributes for innocent reasons — a family sharing a device, a shared office IP — labeled non-fraud, so the model/graph heuristics can't just learn "sharing = fraud."
5. **Ground truth**: every transaction gets `is_fraud`; every synthetic ring gets a `ring_id` and a list of member accounts, used only for evaluating ring-detection coverage, never fed to the model as a feature.
6. **Splitting — temporal, not random**: sort all data by timestamp; take the earliest ~60% as train, next ~20% as validation, final ~20% as held-out test. This prevents leakage where a model "sees the future" of an account's later behavior during training, and it's realistic — in production you never train on data from after the point you're making decisions.
7. **Preventing pattern leakage between splits**: generate fraud rings and individual fraud patterns as *randomized* rather than fixed templates — randomize amounts, timing offsets, cluster sizes, and which specific entity types are shared, separately per split, so the test set contains structurally similar but not identical fraud instances to what appeared in training. Explicitly hold out some fraud *pattern variants* (e.g., one specific structuring pattern) entirely from train/val and only introduce them in test, to demonstrate generalization rather than memorization.
8. **Feature engineering / threshold tuning**: done entirely on train + validation.
9. **Final evaluation**: run the full pipeline once on held-out test, report metrics, and do not go back and adjust anything based on those numbers.

**Metrics and why they matter here:**
- **Precision / Recall / F1** on transaction-level fraud — the baseline classifier health check.
- **False positive rate** — arguably the *most business-relevant* metric for a payments company, since blocking legitimate transactions has direct revenue and trust cost; report this prominently, not as an afterthought.
- **Fraud-ring detection coverage**: of the synthetic rings you injected, what fraction had a majority of their members correctly clustered together and correctly flagged as high-risk? This is your headline "network intelligence" metric and the one a pure transaction classifier cannot achieve by construction — compute it explicitly as a baseline-vs-your-system comparison.
- **Financial impact estimate**: sum the transaction amounts correctly held (`value protected`) vs. the amounts of legitimate transactions incorrectly held (`value wrongly blocked`) — this translates your metrics into a number a business judge immediately understands.

---

## Part K — Demo Architecture (5 minutes)

1. **(0:00–0:30) One normal transaction** — submit via the dashboard, show instant ALLOW with a clean low score. Sets the baseline fast.
2. **(0:30–1:30) One suspicious transaction from a mule-style account** — submit it, show the score jump, and immediately pull up the **connected-entity subgraph visualization** showing the cluster of accounts sharing a device/beneficiary. This is the moment that should make the value obvious — a transaction that looks unremarkable alone is HOLD-worthy because of its network.
3. **(1:30–2:15) Evidence + explanation panel** — show the score breakdown (transaction/anomaly/graph/historical) and the LLM-generated evidence-grounded explanation.
4. **(2:15–2:45) Audit trail** — show the logged record: inputs, sub-scores, model version, decision, timestamp — emphasize this is what makes the system compliant/auditable, not a black box.
5. **(2:45–3:45) Evaluation metrics screen** — precision/recall/F1/FPR on held-out test, and the headline comparison: **"transaction-only baseline caught X% of ring members; our network-aware system caught Y%"** — this single comparison is your strongest selling point, lead with it.
6. **(3:45–4:30) Financial impact number** — "₹X of fraudulent value would have been prevented on held-out data, at a false-positive cost of ₹Y" — translates the whole system into a business outcome.
7. **(4:30–5:00) Close** — one slide: problem, approach, what's MVP vs what you'd build next (GNN/Neo4j/streaming as explicit future work), and why this matters to Razorpay specifically.

**What should be visually on-screen the whole time:** a simple dashboard with (a) transaction feed, (b) score gauge + action, (c) graph view, (d) evidence/explanation panel, (e) metrics tab. Don't build five separate tools — one dashboard, multiple tabs.

---

## Part L — Technology Stack

| Technology | Use it? | Why |
|---|---|---|
| Python | Yes | Data generation, feature engineering, all ML |
| FastAPI | Yes | Lightweight API for `/score-transaction`, easy to demo live, minimal boilerplate |
| PostgreSQL | Yes | Store transactions, account features, precomputed graph features, audit log — one database, no need for anything more exotic |
| Neo4j | **No** | Graph fits in memory; `networkx` does everything you need without an extra service/deployment risk |
| scikit-learn | Yes | Isolation Forest, preprocessing, train/val/test utilities, SHAP-compatible pipelines |
| XGBoost | Yes | Primary supervised classifier — strong on tabular data, fast to train, gives interpretable feature importances |
| PyTorch | **No** | Only needed if you build a GNN, which you're explicitly not doing for the MVP |
| networkx / python-louvain | Yes | Graph construction, connected components, community detection — does the "fraud ring" job without a graph DB |
| React / Next.js (or even a simple Streamlit app) | Yes, but consider Streamlit first | You need a dashboard fast; Streamlit gets you a working, good-looking dashboard in a fraction of the time of a React app for a team this size. Use React/Next.js only if someone on the team is already fast in it and wants a more polished look |
| LLM API (Claude/OpenAI) | Yes | Explanation layer only, called async, with output validation as described in Part H |

**Explicitly avoid:** message queues (Kafka/RabbitMQ), Kubernetes, microservices split across multiple deployable services, real-time streaming frameworks, any cloud infra beyond a single deployable app + a managed Postgres instance. None of these help the demo; all of them add failure surface right before presenting.

---

## Part M — MVP vs Advanced

### MVP (must-haves)
- Synthetic data generator (legitimate + individual fraud + ring fraud + benign look-alike clusters)
- Feature engineering pipeline
- XGBoost classifier + Isolation Forest
- `networkx`-based shared-entity graph + connected components/Louvain clustering
- Weighted risk fusion + threshold-based decision engine
- Postgres-backed audit log
- LLM explanation layer with evidence-grounding + fallback template
- Dashboard: transaction feed, score/decision view, graph visualization, evidence panel, metrics tab
- Full train/val/test pipeline with leakage-safe temporal split and reported metrics (P/R/F1/FPR/ring coverage/financial impact)

### Advanced (only if time remains, and explicitly pitched as "considered and deferred")
- GNN-based embeddings as an alternative to hand-crafted graph features, benchmarked *against* the MVP approach
- Neo4j as the graph store for incremental, larger-scale updates
- Streaming ingestion (Kafka) to simulate real-time transaction arrival instead of batch replay
- Multi-step LLM agent that can query additional evidence on demand (e.g., "check if this beneficiary also appears in other flagged clusters") rather than only rendering pre-computed evidence
- Human-in-the-loop feedback loop where reviewer overrides retrain the model
- Additional fraud typologies beyond mule networks (chargeback fraud, promo abuse)

### Explicitly do NOT build for MVP
- A live GNN
- Neo4j
- Kafka/streaming infra
- Kubernetes/multi-service deployment
- An autonomous multi-agent LLM system making decisions

---

## Part N — Architecture Diagram

```mermaid
flowchart TB
    subgraph Offline["Offline / Batch Pipeline (async)"]
        SDG[Synthetic Data Generator] --> FE[Feature Engineering]
        SDG --> GB[Graph Builder\nnetworkx: components + Louvain]
        FE --> TRAIN[Model Training\nXGBoost + Isolation Forest]
        TRAIN --> TUNE[Threshold Tuning\non validation set only]
        TUNE --> EVAL[Held-out Test Evaluation\nP/R/F1/FPR/Ring Coverage/Impact]
        GB --> GFS[(Graph Feature Store\nPostgres)]
    end

    subgraph Online["Online / Real-Time Path (sync)"]
        TXN[Incoming Transaction] --> FS[Feature Service]
        FS --> RM[Transaction Risk Model\nXGBoost + Isolation Forest]
        FS --> GFL[Graph Signal Lookup\nreads GFS, no live graph compute]
        RM --> RF[Risk Fusion Engine]
        GFL --> RF
        RF --> DE[Decision Engine\nALLOW / REVIEW / HOLD]
        DE --> AL[(Audit Log\nPostgres)]
        DE --> RESP[Response to Caller]
    end

    subgraph Explain["Explanation Path (async, non-blocking)"]
        AL -.-> EV[Evidence Bundle Builder]
        EV --> LLM[LLM Explanation Layer]
        LLM --> VAL[Output Validator\nchecks vs evidence bundle]
        VAL -->|valid| DASH
        VAL -->|invalid| TMPL[Templated Fallback Text] --> DASH
    end

    GFS -.reads.-> GFL
    TRAIN -.deploys.-> RM
    TUNE -.sets thresholds.-> DE
    AL --> DASH[Dashboard\nfeed / score / graph / evidence / metrics]

    classDef sync fill:#dbe9ff,stroke:#3366cc;
    classDef async fill:#fde9d9,stroke:#cc6600;
    class TXN,FS,RM,GFL,RF,DE,AL,RESP sync;
    class SDG,FE,GB,TRAIN,TUNE,EVAL,EV,LLM,VAL,TMPL async;
```

---

## Part O — Final Recommendation

1. **Build:** a Network-Aware Transaction Risk Engine — transaction-level ML fraud scoring fused with graph-based fraud-ring detection using shared-entity graphs and community detection (not GNNs), plus an evidence-grounded LLM explanation layer and a full audit trail.
2. **Why it's worth solving:** individual-transaction fraud scoring is commodity technology; coordinated fraud rings (mule networks, structuring, collusive abuse) are the harder, costlier problem that per-transaction models structurally miss — this is the real differentiator payment platforms need.
3. **Minimum architecture:** FastAPI service with a synchronous scoring path (feature lookup → ML model → precomputed graph feature lookup → risk fusion → decision → audit log) and a fully separate asynchronous explanation path — no component in the explanation path can ever block a decision.
4. **ML/AI approach:** XGBoost (supervised) + Isolation Forest (unsupervised anomaly) for transaction risk; `networkx` connected components/Louvain for fraud-ring detection; a transparent weighted formula (not another model) to fuse signals; an LLM used strictly to rephrase pre-computed, validated evidence into readable explanations.
5. **Key technologies:** Python, FastAPI, PostgreSQL, scikit-learn, XGBoost, networkx, an LLM API, and a fast-to-build dashboard (Streamlit or React). No Neo4j, no PyTorch/GNN, no streaming infra, no Kubernetes.
6. **Key evaluation metrics:** Precision/Recall/F1 and false-positive rate on transaction-level classification; fraud-ring detection coverage (fraction of injected rings correctly clustered and flagged) as the headline network-value metric; estimated financial impact (value protected vs. value wrongly blocked) as the business-facing number.
7. **Most impressive demo moment:** submitting a single transaction that looks individually unremarkable, then instantly revealing the connected-account graph and evidence that justifies a HOLD — followed immediately by the metric comparing your network-aware system's ring-detection coverage against a transaction-only baseline.
8. **What NOT to build:** GNNs, Neo4j, real-time streaming infrastructure, multi-agent autonomous LLM systems, microservice sprawl — all explicitly mentioned as considered-and-deferred, which itself signals engineering maturity to judges.
9. **Biggest technical risk:** synthetic data quality — if fraud rings are too obviously injected (or benign look-alike clusters are skipped), your evaluation numbers will look artificially perfect and won't hold up to a judge's scrutiny; budget real time for making the synthetic generator's fraud patterns subtle and varied, not just for the ML code.
10. **Realistic plan for a small team (assume ~48–72 hours):**
    - **Phase 1 (first ~20%):** synthetic data generator (legitimate + fraud + rings + benign look-alikes) — this is the foundation everything else depends on, don't rush it.
    - **Phase 2 (~25%):** feature engineering, XGBoost + Isolation Forest training, graph builder + community detection, graph feature store.
    - **Phase 3 (~20%):** risk fusion engine, decision engine, FastAPI service, audit log, threshold tuning on validation set.
    - **Phase 4 (~15%):** LLM explanation layer with evidence-grounding and fallback.
    - **Phase 5 (~15%):** dashboard, held-out test evaluation run, financial impact calculation.
    - **Phase 6 (last ~5%):** demo rehearsal end-to-end, including deliberately testing the LLM-down failure path so you can show it gracefully degrading live if a judge asks.
