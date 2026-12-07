"""HTTP endpoint for the job feed: GET /jobs?city=Pune&q=analyst"""
from __future__ import annotations

from flask import Flask, Response, jsonify, request

from jobfeed.feed import Job, load, search


def create_app(jobs: list[Job] | None = None) -> Flask:
    """Build the app. Pass jobs to use your own data, for example in tests."""
    app = Flask(__name__)
    # Load once at startup, not on every request.
    all_jobs = load() if jobs is None else jobs

    @app.get("/jobs")
    def list_jobs() -> Response:
        return jsonify(search(all_jobs, city=request.args.get("city"), role_contains=request.args.get("q")))

    return app


# Used by `gunicorn app:app`.
app = create_app()

if __name__ == "__main__":
    app.run()
