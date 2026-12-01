#!/usr/bin/env python3
"""Fetch latest Pakistan job headlines from Google News RSS (stdlib only).

Writes jobs.json: {updated_at, jobs:[{title, link, source, date, category}]}
Headlines + source + outbound link only -- no article text is copied.
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

QUERIES = [
    ("pakistan army jobs", "Army"),
    ("punjab police jobs pakistan", "Police"),
    ("bank jobs pakistan vacancy", "Bank"),
    ("teaching jobs pakistan", "Teaching"),
    ("health department jobs pakistan", "Health"),
    ("engineering jobs pakistan", "Engineering"),
    ("fpsc ppsc nts jobs pakistan", "Government"),
    ("government jobs pakistan 2026", "Government"),
]

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"}
OUT = Path(__file__).resolve().parent / "jobs.json"
CAP = 60


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def fetch(query):
    q = urllib.parse.quote(query)
    url = (f"https://news.google.com/rss/search?q={q}"
           f"&hl=en-PK&gl=PK&ceid=PK:en")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def parse(xml_bytes, category):
    items = []
    root = ET.fromstring(xml_bytes)
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pub = (it.findtext("pubDate") or "").strip()
        src_el = it.find("source")
        source = (src_el.text or "").strip() if src_el is not None else ""
        if not title or not link:
            continue
        # Google News appends " - Source" to titles; strip it when it
        # duplicates the <source> element.
        if source and title.lower().endswith(" - " + source.lower()):
            title = title[: -(len(source) + 3)].strip()
        try:
            dt = parsedate_to_datetime(pub)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            iso = dt.astimezone(timezone.utc).isoformat()
        except Exception:
            iso = ""
        items.append({
            "title": title,
            "link": link,
            "source": source or "Google News",
            "date": iso,
            "category": category,
        })
    return items


def main():
    seen = {}
    for query, category in QUERIES:
        try:
            items = parse(fetch(query), category)
        except Exception as e:
            print(f"WARN: query {query!r} failed: {e}", file=sys.stderr)
            continue
        for item in items:
            key = norm_title(item["title"])
            if not key:
                continue
            old = seen.get(key)
            if old is None or item["date"] > old["date"]:
                seen[key] = item
    jobs = sorted(seen.values(), key=lambda j: j["date"], reverse=True)[:CAP]
    data = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "jobs": jobs,
    }
    OUT.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    print(f"Wrote {len(jobs)} jobs to {OUT}")


if __name__ == "__main__":
    main()
