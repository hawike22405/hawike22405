"""Run against an isolated, disposable Redis instance and the reviewed course repo."""

import os
import sys
import time
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path.cwd()))
from fastapi.testclient import TestClient
from rate_limiter.app import create_app
from rate_limiter.settings import Settings

head = (int(time.time()) // 60 + 1) * 60
settings = Settings(
    redis_url=os.environ["TEST_REDIS_URL"], redis_key_prefix=f"trace-{uuid4().hex}"
)
app = create_app(settings, clock=lambda: head + offset)
with TestClient(app) as client:
    for offset in range(0, 61, 10):
        response = client.get("/api/demo", headers={"X-Client-ID": "demo"})
        print(
            offset,
            response.status_code,
            response.headers["x-ratelimit-remaining"],
            response.headers.get("retry-after", "—"),
            sep="\t",
        )
