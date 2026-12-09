# Notes

- **What broke:** `normalize_city` only checked lowercase keys (`bangalore` matched, `Bangalore` did not), `min_years` returned `nums[-1]` so `0-2 yrs` became `2` and `1-3 years` became `3`, and `dedupe` was case-sensitive and ignored URL tracking params (`?utm_source=feed`).
- **What I changed:** Made `normalize_city` lowercase the lookup key, changed `min_years` to return `min(int(n) for n in nums)`, updated `dedupe` to normalize `(company, title, normalized_city)` case-insensitively and canonicalize URLs without tracking params, and added `search()` in `jobfeed/feed.py`.
- **Backend endpoint:** Added `app.py` (Python stdlib `http.server`) exposing `GET /jobs?city=...&q=...&fresher_only=...` returning JSON sorted newest first, plus `tests/test_search_and_api.py` and `pyproject.toml`.
- **What I threw away:** Removed `nums[-1]` indexing and case-sensitive dedupe keys, and avoided extra web framework dependencies by using Python's built-in `http.server`.
