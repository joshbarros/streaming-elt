# Architecture

```mermaid
flowchart LR
    P[Producer<br/>event generator] -->|JSON events| K[(Redpanda<br/>Kafka API · topic: repo_events)]
    K --> C[Consumer<br/>kafka-python]
    C --> PG[(Postgres<br/>raw_events)]
    PG --> DBT[dbt<br/>stg_events → fct_events_by_minute]
    PG --> DB[Dashboard<br/>FastAPI · /api/stats]
    DBT --> DB
```

## Flow
- **Producer** emits JSON events (repo, language, stars, ts) to the `repo_events` topic.
- **Redpanda** is a Kafka-API broker (single-node dev mode, constrained memory).
- **Consumer** reads the topic and inserts into Postgres `raw_events` (idempotent by `id`).
- **dbt** models `stg_events` (view) and `fct_events_by_minute` (table) with tests.
- **Dashboard** polls Postgres for total / last-60s / top languages / per-minute counts.

## Footprint
Redpanda dev mode (~768 MB) + Postgres + 3 small Python services. Run on a host with headroom
(e.g., the 15 GB portfolio VPS), not on the constrained analytics host.
