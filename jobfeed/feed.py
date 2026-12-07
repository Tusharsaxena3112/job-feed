"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().lower(),
            j["title"].strip().lower(),
            normalize_city(j["city"]).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter posts by city and title text. Newest first, duplicates removed."""
    # Filter before dedupe, so a senior post can't knock out a fresher one.
    matches = [j for j in jobs if is_fresher(j) or not fresher_only]
    # Newest first, so dedupe keeps the latest copy.
    matches.sort(key=lambda j: j["posted_on"], reverse=True)
    matches = [dict(j, city=normalize_city(j["city"])) for j in dedupe(matches)]
    if city:
        wanted = normalize_city(city).lower()
        matches = [j for j in matches if j["city"].lower() == wanted]
    if role_contains:
        text = role_contains.strip().lower()
        matches = [j for j in matches if text in j["title"].lower()]
    return matches

def fresher_feed(jobs):
    return search(jobs)
