import os

API_BASE_URL = os.getenv(
    "ZRESEARCH_API_URL",
    "http://127.0.0.1:8000"
)

RESEARCH_ENDPOINT = f"{API_BASE_URL}/api/research/run"