# System Design – Sales Insight & Alert System (Production-Grade)

## 1) High-Level Architecture
```mermaid
flowchart LR
  subgraph Ingestion
    CRM[CRM + Sales Tools] --> API[API Gateway]
    API --> Stream[Kafka / Pub-Sub]
    API --> Batch[Batch Loader]
  end

  subgraph Processing
    Stream --> StreamProc[Stream Processor]
    Batch --> Orchestrator[Airflow / Dagster]
    StreamProc --> Clean[Data Quality + Contract Checks]
    Orchestrator --> Clean
  end

  subgraph Storage
    Clean --> Lake[Data Lake / Object Store]
    Clean --> Warehouse[Warehouse / Lakehouse]
    Warehouse --> FeatureStore[Feature Store]
  end

  subgraph Modeling
    FeatureStore --> Train[Training Pipeline]
    Train --> Registry[Model Registry]
    FeatureStore --> Score[Batch Scoring]
    Registry --> Score
  end

  subgraph Serving
    Score --> Insights[Insights Engine]
    Insights --> Alerts[Alert Service]
    Insights --> Dashboard[Executive Dashboard]
  end

  subgraph Ops
    Observability[Prometheus/Grafana + Logs] --> Alerts
    Drift[Drift & Bias Monitor] --> Alerts
    CircuitBreaker[Circuit Breaker + Retries] --> API
    KEDA[KEDA Autoscaling] --> StreamProc
  end
```

## 2) Data Flow (End-to-End)
1) CRM events and batch extracts land via API Gateway.
2) Streaming events flow into Kafka/Pub-Sub; batch loads run on schedule.
3) Data Quality and Contract Checks validate schema, ranges, and consistency.
4) Cleaned data lands in Lake/Lakehouse + Warehouse.
5) Feature Store publishes curated features for modeling and alerts.
6) Batch scoring computes driver signals and segment risk.
7) Insights Engine turns scores into prioritized alerts and action plans.
8) Alerts and dashboards surface decisions to CRO/RevOps.

## 3) Core Components and Responsibilities
- **API Gateway:** Auth, rate limiting, schema validation, audit logs.
- **Stream Processor:** Real-time stage changes, SLA breaches, cycle-time alerts.
- **Orchestrator:** Daily/weekly pipelines for EDA, scoring, and summaries.
- **Feature Store:** Single source of truth for training + scoring features.
- **Model Registry:** Versioned models with approvals and rollback.
- **Insights Engine:** Converts scores into business-language actions.
- **Alert Service:** Sends prioritized alerts with revenue risk context.

## 4) Example Alerts & Insights
- "Qualified stage friction +12% vs baseline (high severity)."
- "Partner lead source revenue-at-risk = 1.1M (high)."
- "Europe region win rate down 3.5 pp QoQ (high)."
- "Inbound leads show +1.5 pp uplift; increase routing volume."

## 5) Cadence
- **Real-time:** Stage SLA breaches and critical segment drops.
- **Daily:** Driver recalculation, revenue-at-risk, alert summary.
- **Weekly:** Trend summaries, executive report, action effectiveness review.
- **Monthly:** Baseline recalibration, model review, drift analysis.

## 6) Reliability & Scalability
- **Circuit breakers + retries** for CRM and enrichment APIs.
- **KEDA autoscaling** based on Kafka/Pub-Sub depth.
- **Dead-letter queues** for malformed events.
- **Idempotency keys** for replay-safe ingestion.
- **Backfill window** for delayed close dates.

## 7) Monitoring & Governance
- **Observability:** metrics, traces, logs (SLOs for pipeline latency).
- **Data quality metrics:** missing rate, schema drift, outliers.
- **Model monitoring:** drift, performance decay, bias checks.
- **Audit logs:** change history of alerts and interventions.

## 8) Failure Cases & Limitations
- Late or incorrect close dates.
- Stage mislabeling or inconsistent stage definitions.
- Seasonal patterns misread as anomalies.
- Pipeline mix shift causing false positives.
- Missing rep activity data reduces explanatory power.

## 9) Design Decisions & Tradeoffs
- **Kafka/Pub-Sub vs direct DB polling:** chosen for scalability and low latency.
- **Batch + streaming hybrid:** ensures both real-time alerts and stable aggregates.
- **Logistic drivers vs black-box models:** interpretability prioritized over accuracy.
- **Feature store centralization:** prevents training/serving skew.

## 9a) Why these choices (and why not the alternatives)
- **Kafka/Pub-Sub over DB polling:** fits event-driven CRM updates and near-real-time alerts with backpressure control. Polling is simpler but adds latency and load spikes under scale.
- **Hybrid batch + streaming over batch-only:** streaming catches fast-moving risks (stage SLA breaches) while batch provides stable, auditable metrics. Batch-only misses timely interventions.
- **Logistic drivers over black-box models:** CRO adoption depends on explainability and playbook mapping. Complex models add marginal lift but reduce trust and governance clarity.
- **Feature store over ad-hoc joins:** guarantees consistent features between training and scoring, reducing silent drift. Ad-hoc pipelines are faster to build but fragile in production.
- **Airflow/Dagster over cron:** supports dependency management, retries, and backfills needed for business reporting. Cron is brittle for multi-step pipelines.
- **Lakehouse + warehouse over warehouse-only:** handles raw and curated data, supports replay and auditability. Warehouse-only loses raw lineage needed for debugging and reprocessing.
- **KEDA autoscaling over static worker pools:** handles bursty event traffic while controlling cost. Static sizing either overpays or drops latency during spikes.

## 10) Security & Compliance
- RBAC for data access.
- PII masking in logs and dashboards.
- Data retention policies and deletion workflows.
- Compliance audits for alert usage.

## 11) Productization View
A production system would expose:
- **Executive dashboard** with prioritized actions and ROI estimates.
- **RevOps console** for root-cause analysis and playbook management.
- **Experimentation hub** to validate intervention impact.

This design is defendable, scalable, and built for decision intelligence at enterprise scale.
