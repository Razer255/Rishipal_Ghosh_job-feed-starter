from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
INDEX_PATH = BASE_DIR / "static" / "index.html"

app = FastAPI(title="Fresher Job Feed")


@app.get("/")
def home():
    return FileResponse(INDEX_PATH, media_type="text/html")


@app.get("/health")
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
