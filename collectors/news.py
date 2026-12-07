import html
import re
import time
import urllib.parse
from datetime import datetime, timezone, timedelta

import feedparser

from .common import Signal, contains_any

BASE = "https://news.google.com/rss/search"


def feed_url(query: str, days: int, hl: str, gl: str, ceid: str) -> str:
    q = urllib.parse.quote(f"{query} when:{days}d")
    return f"{BASE}?q={q}&hl={hl}&gl={gl}&ceid={urllib.parse.quote(ceid)}"


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text or ""))).strip()


def parse_feed(parsed, region: str, query: str, must, exclude, max_age_days: int):
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_age_days + 1)
    out = []
    for e in parsed.entries:
        title = clean(e.get("title", ""))
        summary = clean(e.get("summary", ""))
        published = e.get("published_parsed")
        if published and datetime(*published[:6], tzinfo=timezone.utc) < cutoff:
            continue
        text = f"{title} {summary}"
        if must and not contains_any(text, must):
            continue
        if exclude and contains_any(text, exclude):
            continue
        source = clean(e.get("source", {}).get("title", "")) if isinstance(e.get("source"), dict) else ""
        out.append(
            Signal(
                source=f"Google News{(' / ' + source) if source else ''}",
                kind="Haber",
                company="",
                title=title,
                summary=summary if summary != title else "",
                url=e.get("link", ""),
                region=region,
                keyword=query,
            )
        )
    return out


def collect(cfg) -> list:
    signals = []
    days = cfg.get("news_days", 3)
    for block in cfg.get("news", []):
        for q in block["queries"]:
            url = feed_url(q, days, block["hl"], block["gl"], block["ceid"])
            try:
                parsed = feedparser.parse(url, agent="Mozilla/5.0 (asp-leadgen)")
                signals += parse_feed(parsed, block["region"], q, cfg.get("news_must_match"), cfg.get("news_exclude"), days)
            except Exception as exc:
                print(f"news error [{q}]: {exc}")
            time.sleep(1.5)
    return signals
