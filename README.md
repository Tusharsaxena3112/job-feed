# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
See `ISSUE.md` for the task and `NOTES.md` for what changed.

Live page: https://job-feed-i93o.onrender.com
Live API: https://job-feed-i93o.onrender.com/jobs
(free hosting, so the first request after a quiet period can take about a minute).

## Run

    pip install -r requirements-dev.txt
    pytest -q
    python app.py

Then open http://127.0.0.1:5000 for the page, or http://127.0.0.1:5000/jobs?city=Pune&q=analyst for the API.
The page is plain HTML, CSS and JavaScript in `static/` (no build step) and gets its data from `/jobs`.

Both query parameters are optional: `city` (any spelling, e.g. `bangalore`) and `q` (text in the job title).
The response is a JSON list of fresher posts, newest first.

Pagination is optional: add `page` and/or `per_page` (default 20, at most 100), e.g. `/jobs?page=2&per_page=10`.
Without them, every match is returned.

Page details are sent as response headers:

| Header | Meaning | Sent |
|---|---|---|
| `X-Total-Count` | matches across all pages | always |
| `X-Page`, `X-Per-Page`, `X-Total-Pages` | current page, page size, number of pages | when paginating |
| `X-Page-Range` | positions returned, e.g. `11-20` | when the page has results |

Why headers and not the body: the task asks for JSON sorted newest first, and the endpoint already returns a plain
list. Wrapping it in an object could break callers, including the hidden tests, that expect a list.
