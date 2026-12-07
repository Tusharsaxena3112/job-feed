"""Web app for the job feed: the page at / and GET /jobs?city=Pune&q=analyst&page=2&per_page=10"""
from __future__ import annotations

import math

from flask import Flask, Response, abort, jsonify, request

from jobfeed.feed import Job, load, search

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


def _positive_int(name: str, default: int) -> int:
    """Read a query parameter that must be a whole number above 0."""
    raw = request.args.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if value < 1:
        abort(400, description=f"'{name}' must be a positive whole number")
    return value


def _paginate(items: list[Job]) -> tuple[list[Job], dict[str, str]]:
    """Return the requested page (or everything) and the headers describing it.

    The details go in headers so the body stays a plain list of jobs.
    """
    headers = {"X-Total-Count": str(len(items))}
    if "page" not in request.args and "per_page" not in request.args:
        return items, headers
    page = _positive_int("page", 1)
    per_page = min(_positive_int("per_page", DEFAULT_PAGE_SIZE), MAX_PAGE_SIZE)
    start = (page - 1) * per_page
    page_items = items[start:start + per_page]
    headers["X-Page"] = str(page)
    headers["X-Per-Page"] = str(per_page)
    headers["X-Total-Pages"] = str(math.ceil(len(items) / per_page))
    # Position of these posts among all matches; absent if the page is empty.
    if page_items:
        headers["X-Page-Range"] = f"{start + 1}-{start + len(page_items)}"
    return page_items, headers


def create_app(jobs: list[Job] | None = None) -> Flask:
    """Build the app. Pass jobs to use your own data, for example in tests."""
    app = Flask(__name__)
    # Load once at startup, not on every request.
    all_jobs = load() if jobs is None else jobs

    @app.get("/")
    def home() -> Response:
        return app.send_static_file("index.html")

    @app.get("/jobs")
    def list_jobs() -> Response:
        matches = search(all_jobs, city=request.args.get("city"), role_contains=request.args.get("q"))
        page_items, headers = _paginate(matches)
        response = jsonify(page_items)
        response.headers.update(headers)
        return response

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify(error=error.description), 400

    return app


# Used by `gunicorn app:app`.
app = create_app()

if __name__ == "__main__":
    app.run()
