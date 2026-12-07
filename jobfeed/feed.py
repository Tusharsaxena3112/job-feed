"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path

Job = dict[str, str]

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
ENTRY_LEVEL_KEYWORDS = ("fresher", "intern")
MAX_FRESHER_YEARS = 1


def load(path: str | Path = DEFAULT_DATA_PATH) -> list[Job]:
    """Read job posts from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city: str) -> str:
    """Return one standard spelling for a city."""
    name = city.strip()
    return CITY_ALIASES.get(name.lower(), name.title())


def min_years(experience: str) -> int | None:
    """Smallest number of years a post accepts, or None if it doesn't say.

    'Fresher' and 'Internship' count as 0.
    """
    text = experience.lower()
    if any(word in text for word in ENTRY_LEVEL_KEYWORDS):
        return 0
    return min(map(int, re.findall(r"\d+", text)), default=None)


def is_fresher(job: Job) -> bool:
    """True if the post accepts someone with at most MAX_FRESHER_YEARS."""
    years = min_years(job["experience"])
    return years is not None and years <= MAX_FRESHER_YEARS


def _dedupe_key(job: Job) -> tuple[str, str, str]:
    """What makes two posts the same: company, title and city (not the URL)."""
    return (
        job["company"].strip().lower(),
        job["title"].strip().lower(),
        normalize_city(job["city"]).lower(),
    )


def dedupe(jobs: Iterable[Job]) -> list[Job]:
    """Drop repeated posts, keeping the first one seen."""
    unique: dict[tuple[str, str, str], Job] = {}
    for job in jobs:
        unique.setdefault(_dedupe_key(job), job)
    return list(unique.values())


def search(
    jobs: Iterable[Job],
    city: str | None = None,
    role_contains: str | None = None,
    fresher_only: bool = True,
) -> list[Job]:
    """Filter posts by city and title text. Newest first, duplicates removed.

    A blank city or role means "no filter". The input is not modified.
    """
    city = (city or "").strip()
    role = (role_contains or "").strip().lower()

    # Filter before dedupe, so a senior post can't knock out a fresher one.
    if fresher_only:
        jobs = filter(is_fresher, jobs)
    # Newest first, so dedupe keeps the latest copy.
    newest_first = sorted(jobs, key=lambda job: job["posted_on"], reverse=True)
    results = [dict(job, city=normalize_city(job["city"])) for job in dedupe(newest_first)]

    if city:
        wanted = normalize_city(city).lower()
        results = [job for job in results if job["city"].lower() == wanted]
    if role:
        results = [job for job in results if role in job["title"].lower()]
    return results


def fresher_feed(jobs: Iterable[Job]) -> list[Job]:
    """The default feed: every fresher post, newest first."""
    return search(jobs)
