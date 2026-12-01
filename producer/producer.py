import json
import os
import random
import time
import uuid

from kafka import KafkaProducer

BOOTSTRAP = os.environ.get("KAFKA", "redpanda:9092")
TOPIC = os.environ.get("TOPIC", "repo_events")

producer = KafkaProducer(bootstrap_servers=BOOTSTRAP, value_serializer=lambda v: json.dumps(v).encode())
langs = ["Python", "Go", "TypeScript", "Java", "Rust", "HCL", "C#"]
repos = [f"repo-{i:03d}" for i in range(1, 41)]

print(f"producer -> {BOOTSTRAP} topic={TOPIC}", flush=True)
while True:
    event = {
        "id": uuid.uuid4().hex[:12],
        "repo": random.choice(repos),
        "language": random.choice(langs),
        "stars": random.randint(0, 500),
        "ts": time.time(),
    }
    producer.send(TOPIC, event)
    time.sleep(0.5)
