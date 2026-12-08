# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed (176 posts after cleaning).
Run the tests: `pip install -r requirements.txt && python -m pytest -q`.

## Run the API locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open in your browser or query:
- `http://127.0.0.1:8000/jobs`
- `http://127.0.0.1:8000/jobs?city=Pune&q=analyst`
- `http://127.0.0.1:8000/jobs?city=bangalore&fresher_only=false`
