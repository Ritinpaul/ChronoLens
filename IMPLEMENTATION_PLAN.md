# ChronoLens Implementation Plan

Project: ChronoLens
Stack: Python, OpenAI API, FAISS, LLM-as-a-Judge, Grafana
Date: 2026-04-20

## 1) Goal
Build an AI-powered observability platform that benchmarks analytical model outputs against ground-truth outcomes, scores decision quality above 90% agreement, monitors embedding space drift over 10,000+ FAISS-indexed points, and visualizes intelligence degradation in real time with configurable alerts.

## 2) Success Metrics
- Judge quality: >= 90% agreement with ground-truth adjudication set
- Drift coverage: >= 10,000 embeddings tracked in FAISS
- Monitoring latency: metric refresh interval <= 1 minute for dashboards
- Alert quality: <= 5% false-positive alert rate after threshold tuning
- Dashboard completeness: 3 live dashboards with drill-down capability

## 3) MVP Scope
In scope:
1. Prediction and ground-truth ingestion
2. Metric computation (accuracy, precision, recall, calibration error)
3. LLM-as-a-Judge scoring pipeline
4. FAISS embedding index and drift statistics
5. Dynamic threshold alerts
6. Grafana dashboards (3 views)

Out of scope for MVP:
- Full annotation web UI
- Multi-model A/B orchestration
- Automated retraining loop

## 4) High-Level Architecture
1. Data Ingestor
- Pulls model predictions and later-arriving ground truth records.
- Normalizes schema and stores in PostgreSQL.

2. Evaluation Engine
- Computes deterministic metrics and trend windows.
- Runs LLM-as-a-Judge on sampled or full records for qualitative scoring.

3. Embedding Drift Engine
- Generates embeddings for monitored artifacts.
- Stores vectors in FAISS index.
- Computes drift signals over sliding windows.

4. Alerting Layer
- Applies dynamic thresholds based on baseline windows.
- Emits alert events and severity levels.

5. Dashboard Layer (Grafana)
- Dashboard A: decision quality
- Dashboard B: embedding drift
- Dashboard C: alert health and degradation trend

## 5) Proposed Folder Structure
chronolens/
- app/
  - ingest/
  - evaluation/
  - judge/
  - embeddings/
  - drift/
  - alerts/
  - api/
  - db/
- tests/
- scripts/
- dashboards/
- data/sample/
- docker-compose.yml
- README.md

## 6) Data Model (PostgreSQL)
Tables:
1. model_outputs
- output_id (pk)
- model_name
- input_payload (jsonb)
- prediction
- confidence
- created_at

2. ground_truth
- gt_id (pk)
- output_id (fk)
- true_label
- adjudicated_at

3. eval_metrics
- metric_time
- model_name
- accuracy
- precision
- recall
- f1
- calibration_error
- decision_quality_score

4. judge_scores
- judge_id (pk)
- output_id (fk)
- llm_model
- score
- rationale
- agreement_with_truth
- created_at

5. embedding_drift
- drift_time
- cohort_name
- centroid_shift
- nn_distance_shift
- distribution_shift
- drift_score

6. alerts
- alert_id (pk)
- alert_type
- severity
- metric_name
- threshold
- actual_value
- status
- created_at

## 7) API Contract (FastAPI)
1. POST /ingest/predictions
- input: prediction records
- output: accepted/rejected counts

2. POST /ingest/ground-truth
- input: truth records
- output: matched/unmatched counts

3. POST /evaluate/run
- input: model_name, date range
- output: computed metrics and summary

4. POST /judge/run
- input: sample strategy, volume
- output: judge scores and agreement metrics

5. POST /drift/run
- input: cohort and window
- output: drift metrics and score

6. GET /monitor/summary
- output: latest quality, drift, and active alerts

## 8) LLM-as-a-Judge Design
- Prompt template compares prediction to expected decision rubric.
- Returns structured score plus rationale.
- Calibrated against gold-labeled benchmark set.
- Tracks judge consistency and agreement over time.

Evaluation policy:
1. Daily sampled judge run for cost control.
2. Full judge run on release candidates.
3. Alert if judge agreement drops below threshold.

## 9) Embedding Drift Analysis Design
Signals:
1. Centroid shift between baseline and current window
2. Nearest-neighbor distance distribution shift
3. Cohort-level divergence score
4. Drift severity classification (low, medium, high)

Data volume target:
- Track and compare >= 10,000 vectors in FAISS index

## 10) Grafana Dashboards (3)
Dashboard 1: Decision Quality Monitor
- Accuracy, precision, recall, f1 trends
- Judge agreement and calibration error

Dashboard 2: Embedding Drift Monitor
- Drift score timeline
- Centroid shift and nn distance shifts
- Cohort-wise drift heatmap

Dashboard 3: Intelligence Degradation and Alerts
- Active alerts by severity
- Degradation trend line
- Threshold breach events and alert resolution times

## 11) Phase-Wise Implementation Plan (12 Days)

### Phase 1: Core Platform and Data Intake (Days 1-2)
Step 1 (Day 1): Bootstrap and schema
- Setup project scaffolding, DB schema, lint/test pipeline.
- Deliverable: local stack starts and migrations run.

Step 2 (Day 2): Prediction and truth ingestion
- Implement ingest APIs and record linkage.
- Deliverable: prediction-truth matching works.

Phase 1 exit criteria:
- Data pipeline accepts prediction and ground-truth events.
- Linked records can be queried for evaluation.

### Phase 2: Evaluation and Judge Intelligence (Days 3-5)
Step 1 (Day 3): Deterministic evaluation metrics
- Add core quality metrics and rolling windows.
- Deliverable: eval_metrics table filled per run.

Step 2 (Day 4): Judge pipeline foundation
- Build OpenAI API integration and prompt template.
- Deliverable: judge scores generated for test sample.

Step 3 (Day 5): Judge validation
- Compare judge output with gold set and calibrate.
- Deliverable: >= 90% agreement on validation set.

Phase 2 exit criteria:
- Deterministic and judge-based quality metrics are available.
- Agreement threshold is met on validation dataset.

### Phase 3: Embeddings, Drift, and Alerting Core (Days 6-8)
Step 1 (Day 6): Embedding generation and FAISS index
- Add embedding creation and index persistence.
- Deliverable: 10,000+ vectors indexed.

Step 2 (Day 7): Drift metrics engine
- Implement centroid and distance-shift calculations.
- Deliverable: drift scores emitted on schedule.

Step 3 (Day 8): Dynamic alert thresholds
- Add baseline-based threshold logic and alert writer.
- Deliverable: alert events for synthetic anomalies.

Phase 3 exit criteria:
- Drift computation is stable over replayed windows.
- Alerting logic fires correctly for controlled degradations.

### Phase 4: Monitoring Experience (Days 9-10)
Step 1 (Day 9): Monitoring API
- Build summary and drill-down endpoints.
- Deliverable: one endpoint gives full monitor snapshot.

Step 2 (Day 10): Grafana dashboards
- Create and wire 3 dashboards.
- Deliverable: live visual monitoring with filters.

Phase 4 exit criteria:
- APIs support dashboard and alert drill-down use cases.
- Three dashboards show fresh data and operational trends.

### Phase 5: Validation and Portfolio Packaging (Days 11-12)
Step 1 (Day 11): Performance and quality validation
- Run refresh and false-positive tuning cycles.
- Deliverable: alert precision report and runtime profile.

Step 2 (Day 12): Final polish and evidence pack
- README, architecture diagram, screenshots, demo script.
- Deliverable: recruiter-ready portfolio asset.

Phase 5 exit criteria:
- Monitoring quality targets are met.
- Portfolio evidence is complete and presentation-ready.

## 12) Testing and Verification
Automated tests:
- Unit: metric formulas, drift calculations, threshold logic
- Integration: ingest -> evaluate -> judge -> drift -> alert path
- Contract: API response schemas and failure cases

Verification gates:
- All tests green
- Judge agreement >= 90%
- Drift metrics stable across fixed replay dataset
- Dashboard refresh and alert triggers validated

## 13) Deployment Plan (MVP)
- Docker Compose stack: API, worker, PostgreSQL, Grafana
- Optional background scheduler for periodic evaluation jobs
- Environment profiles for local and EC2 deployment

## 14) Resume Proof Checklist
- Validation report proving >= 90% decision quality scoring accuracy
- Evidence of 10,000+ FAISS vector drift monitoring
- Screenshots of 3 Grafana dashboards
- Alert threshold tuning report with false-positive rate
