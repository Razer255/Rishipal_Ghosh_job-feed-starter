"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

_TRACKING_PARAM_PREFIXES = ("utm_",)
_TRACKING_PARAMS = {"fbclid", "gclid", "ref", "source"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _clean_text(value):
    if value is None:
        return ""
    return " ".join(str(value).split())


def normalize_city(city):
    c = _clean_text(city)
    if not c:
        return ""
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = _clean_text(experience).lower()
    if not e:
        return None
    if "fresher" in e or "intern" in e:
        return 0
    if re.search(r"\b(up\s*to|upto|under|less\s*than|max)\b|<", e) and re.search(r"\d", e):
        return 0
    matches = re.findall(r"(\d+)\s*(months?|mos?|yrs?|years?)?", e)
    if not matches:
        return None
    has_year_unit = any(u.startswith("y") for _, u in matches if u)
    has_month_unit = any(u.startswith("m") for _, u in matches if u)
    years = []
    for num_str, unit in matches:
        val = int(num_str)
        if unit.startswith("m") or (has_month_unit and not has_year_unit):
            years.append(val // 12)
        else:
            years.append(val)
    return min(years)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    raw = _clean_text(url)
    if not raw:
        return ""
    parts = urlsplit(raw)
    kept_params = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith(_TRACKING_PARAM_PREFIXES)
        and k.lower() not in _TRACKING_PARAMS
    ]
    clean_query = urlencode(kept_params)
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, clean_query, ""))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, or canonical URL)."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (
            _clean_text(j.get("company")).lower(),
            _clean_text(j.get("title")).lower(),
            normalize_city(j.get("city")).lower(),
        )
        canonical = _canonical_url(j.get("url"))
        if k in seen_keys or (canonical and canonical in seen_urls):
            continue
        seen_keys.add(k)
        if canonical:
            seen_urls.add(canonical)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(j for j in jobs if is_fresher(j))]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, deduplicate, normalize, and sort jobs newest first."""
    results = (
        fresher_feed(jobs)
        if fresher_only
        else [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    )

    target_city = normalize_city(city)
    if target_city:
        results = [j for j in results if j["city"] == target_city]

    query = _clean_text(role_contains).lower()
    if query:
        results = [j for j in results if query in _clean_text(j.get("title")).lower()]

    return sorted(results, key=lambda j: _clean_text(j.get("posted_on")), reverse=True)
