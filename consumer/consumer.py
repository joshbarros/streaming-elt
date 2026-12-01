import json
import os

import psycopg2
from kafka import KafkaConsumer

BOOTSTRAP = os.environ.get("KAFKA", "redpanda:9092")
TOPIC = os.environ.get("TOPIC", "repo_events")
DB = dict(
    host=os.environ.get("DB_HOST", "postgres"),
    port=int(os.environ.get("DB_PORT", "5432")),
    dbname=os.environ.get("DB_NAME", "stream"),
    user=os.environ.get("DB_USER", "stream"),
    password=os.environ.get("DB_PASSWORD", "stream"),
)

DDL = """create table if not exists raw_events (
    id text primary key, repo text, language text, stars int, ts timestamptz
)"""


def connect():
    return psycopg2.connect(**DB)


conn = connect()
with conn, conn.cursor() as cur:
    cur.execute(DDL)
conn.commit()

consumer = KafkaConsumer(
    TOPIC, bootstrap_servers=BOOTSTRAP, auto_offset_reset="earliest",
    enable_auto_commit=True, value_deserializer=lambda m: json.loads(m),
    group_id="stream-consumer",
)
print(f"consumer <- {BOOTSTRAP} topic={TOPIC}", flush=True)
for msg in consumer:
    e = msg.value
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "insert into raw_events(id,repo,language,stars,ts) values (%s,%s,%s,%s,to_timestamp(%s)) "
                "on conflict (id) do nothing",
                (e["id"], e["repo"], e["language"], e["stars"], e["ts"]),
            )
    except Exception as ex:  # noqa: BLE001
        print("db error, reconnecting:", str(ex)[:120], flush=True)
        conn = connect()
