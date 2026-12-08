# Notes

- **What broke:** `normalize_city` missed mixed-case aliases, `min_years` took `nums[-1]` and mishandled months/`"up to"`, `dedupe` was case-sensitive and ignored tracking params, and `fresher_feed` deduped before `is_fresher` (hiding 12 fresher roles behind senior posts).
- **What changed:** Updated `jobfeed/feed.py` to normalize case/whitespace, handle months (`// 12`) and `"up to"` in `min_years`, dedupe case-insensitively with tracking-param URL stripping, filter `is_fresher` before `dedupe` in `fresher_feed`, and added `search()`.
- **API, UI & tests:** Added tests in `tests/test_search.py`, FastAPI `GET /jobs` + mobile-first UI at `GET /` (`static/index.html`) in `main.py`, `requirements.txt`, `.gitignore`, and run instructions in `README.md`.
- **Thrown away:** Nothing from the starter codebase was removed; duplicate entries and tracking query params (`utm_*`, `fbclid`, `gclid`, `ref`, `source`) are filtered at runtime.
- **Known limits:** Matching on `company + title + city` can merge separate openings, only 4 city aliases are mapped, `search()` sorts `posted_on` as ISO `YYYY-MM-DD` strings, and `main.py` loads `data/jobs.json` per request.
