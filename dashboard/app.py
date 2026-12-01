import os

import psycopg2
from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI(title="Realtime Stream Dashboard")
DB = dict(
    host=os.environ.get("DB_HOST", "postgres"),
    port=int(os.environ.get("DB_PORT", "5432")),
    dbname=os.environ.get("DB_NAME", "stream"),
    user=os.environ.get("DB_USER", "stream"),
    password=os.environ.get("DB_PASSWORD", "stream"),
)


def connect():
    return psycopg2.connect(**DB)


@app.get("/api/stats")
def stats():
    conn = connect()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("select count(*), count(*) filter (where ts > now() - interval '60 seconds') from raw_events")
            total, last60 = cur.fetchone()
            cur.execute("select language, count(*) c from raw_events group by 1 order by c desc limit 6")
            langs = cur.fetchall()
            cur.execute("select date_trunc('minute', ts) m, count(*) c from raw_events group by 1 order by 1 desc limit 12")
            minutes = [(str(m), c) for m, c in cur.fetchall()][::-1]
    finally:
        conn.close()
    return {
        "total": total, "last60": last60,
        "languages": [{"language": l, "c": c} for l, c in langs],
        "minutes": minutes,
    }


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"))
