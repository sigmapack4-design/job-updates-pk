# Job Updates PK

A glassmorphism jobs portal for Pakistan. It lists **headlines only** — every
card links out to the original publisher's article. No article text or images
are copied; all artwork is CSS gradients.

## How it works

- `fetch_jobs.py` pulls job headlines from Google News RSS (Python stdlib
  only) for Army, Police, Bank, Teaching, Health, Engineering and Government
  queries, dedupes them, and writes `jobs.json`.
- `index.html` loads `jobs.json`, renders the newest job as the hero, a
  "Closing Soon / Latest" row, and a filterable/searchable grid.

## Refresh the listings

```bash
python3 fetch_jobs.py
```

Then commit and push `jobs.json` (GitHub Pages serves the update).

## Files

- `index.html` — the whole site (vanilla HTML/CSS/JS)
- `fetch_jobs.py` — RSS fetcher (stdlib only)
- `jobs.json` — generated data, do not hand-edit
