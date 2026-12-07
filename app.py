"""HTTP endpoint for the job feed: GET /jobs?city=Pune&q=analyst"""
from pathlib import Path

from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
# Load once at startup; the path works from any folder.
JOBS = load(Path(__file__).parent / "data" / "jobs.json")

@app.get("/jobs")
def jobs():
    return jsonify(search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q")))

if __name__ == "__main__":
    app.run()
