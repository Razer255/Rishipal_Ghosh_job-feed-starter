from pathlib import Path
from typing import Optional

from fastapi import FastAPI

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"

app = FastAPI(title="Fresher Job Feed")


@app.get("/")
def health():
    return {"status": "ok", "jobs_endpoint": "/jobs"}


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = True,
):
    jobs = load(DATA_PATH)
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
