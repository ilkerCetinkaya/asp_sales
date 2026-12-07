import argparse
import json
import sys
from pathlib import Path

import yaml

from collectors import jobs, news
from collectors.common import norm


def dedupe(signals, seen_urls, seen_titles, known_companies=frozenset()):
    out, urls, titles = [], set(seen_urls), set(seen_titles)
    for s in signals:
        if not s.url:
            continue
        k, t = s.key(), s.title_key()
        if k in urls or t in titles:
            continue
        if s.company and norm(s.company) in known_companies:
            s.summary = ("[CRM'de mevcut firma] " + s.summary).strip()
        urls.add(k)
        titles.add(t)
        out.append(s)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--only", choices=["news", "jobs"])
    args = p.parse_args()

    cfg = yaml.safe_load(Path(__file__).with_name("config.yaml").read_text(encoding="utf-8"))

    collected = []
    if args.only in (None, "news"):
        n = news.collect(cfg)
        print(f"news: {len(n)}")
        collected += n
    if args.only in (None, "jobs"):
        j = jobs.collect(cfg)
        print(f"jobs: {len(j)}")
        collected += j

    if args.dry_run:
        fresh = dedupe(collected, set(), set(), set())[: cfg["max_rows_per_run"]]
        print(json.dumps([s.row() for s in fresh[:20]], ensure_ascii=False, indent=1))
        print(f"would write: {len(fresh)}")
        return 0

    from store import Store

    store = Store(Path(__file__).with_name("data"))
    seen_urls, seen_titles = store.seen()
    fresh = dedupe(collected, seen_urls, seen_titles)[: cfg["max_rows_per_run"]]
    store.save([s.row() for s in fresh])
    print(f"written: {len(fresh)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
