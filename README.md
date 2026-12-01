# streaming-elt

**Streaming ELT** with a Kafka-API broker: Producer → **Redpanda** (`repo_events`) → Consumer →
**Postgres** → **dbt** marts → live dashboard. Near-real-time.

## What it proves
- **Kafka API** (Redpanda) producer/consumer
- **Streaming ingestion** into Postgres (idempotent by event id)
- **dbt** on the streamed raw table (staging → minute marts) with tests
- **Live dashboard** (FastAPI) showing total, last-60s, top languages, per-minute counts

## Run
```bash
docker compose up -d --build
# dashboard: http://localhost:8104
# dbt (one-shot):
docker run --rm --network streaming-elt_default \
  -e DB_HOST=postgres -e DB_NAME=stream -e DB_USER=stream -e DB_PASSWORD=stream \
  -v $PWD/dbt:/dbt -w /dbt ghcr.io/dbt-labs/dbt-postgres:1.9.latest \
  bash -lc "dbt run --profiles-dir . && dbt test --profiles-dir ."
```

## Architecture
See [`ARCHITECTURE.md`](ARCHITECTURE.md).
