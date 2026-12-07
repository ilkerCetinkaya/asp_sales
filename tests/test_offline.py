import sys
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta
from pathlib import Path

import feedparser
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from collectors import news, jobs
from main import dedupe

cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "config.yaml").read_text(encoding="utf-8"))
now = format_datetime(datetime.now(timezone.utc))
old = format_datetime(datetime.now(timezone.utc) - timedelta(days=30))

rss = f"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>Kaynak Gıda Bursa'da yeni fabrika için temel attı - Ekonomi</title><link>https://example.com/a</link><pubDate>{now}</pubDate><description>&lt;a&gt;Kaynak Gıda 40 milyon euroluk üretim tesisi&lt;/a&gt;</description><source url="https://ekonomi.com">Ekonomi</source></item>
<item><title>Lüks rezidans projesi satışa çıktı fabrika arazisinde</title><link>https://example.com/b</link><pubDate>{now}</pubDate></item>
<item><title>Futbol takımı yeni transfer</title><link>https://example.com/c</link><pubDate>{now}</pubDate></item>
<item><title>Eski haber: fabrika açıldı</title><link>https://example.com/d</link><pubDate>{old}</pubDate></item>
</channel></rss>"""

parsed = feedparser.parse(rss)
n = news.parse_feed(parsed, "Türkiye", "test", cfg["news_must_match"], cfg["news_exclude"], 3)
assert [s.url for s in n] == ["https://example.com/a"], [s.url for s in n]
assert n[0].source == "Google News / Ekonomi"
assert "üretim tesisi" in n[0].summary

df = pd.DataFrame([
    {"company": "Şölen Çikolata", "title": "Digital Transformation Specialist", "description": "OPC UA, MQTT, Historian", "location": "Gaziantep", "job_url": "https://ex.com/j1", "site": "indeed"},
    {"company": "Randstad Türkiye", "title": "Automation Engineer", "description": "PLC SCADA", "location": "Bursa", "job_url": "https://ex.com/j2", "site": "indeed"},
    {"company": "Beta Tekstil", "title": "Muhasebe Uzmanı", "description": "excel", "location": "İzmir", "job_url": "https://ex.com/j3", "site": "google"},
    {"company": None, "title": "SCADA", "description": "scada", "location": "", "job_url": "https://ex.com/j4", "site": "google"},
])
j = jobs.rows_from_df(df, {"term": "OPC UA", "location": "Turkey"}, cfg["jobs_must_match"], cfg["jobs_exclude_companies"])
assert [s.company for s in j] == ["Şölen Çikolata"], [s.company for s in j]

dup = n + j + n
fresh = dedupe(dup, {"https://ex com j1".replace(" ", "")}, set(), {"solen cikolata"})
assert len(fresh) == 2, len(fresh)
fresh2 = dedupe(dup, set(), set(), {"solen cikolata"})
assert len(fresh2) == 2
assert fresh2[1].summary.startswith("[CRM'de mevcut firma]")
row = fresh2[0].row()
assert len(row) == 11 and row[9] == "İşlenmedi"
url = news.feed_url('"yeni fabrika" yatırım', 3, "tr", "TR", "TR:tr")
assert url.startswith("https://news.google.com/rss/search?q=") and "when%3A3d" in url
print("all tests passed")

import tempfile
from store import Store, HEADER
with tempfile.TemporaryDirectory() as d:
    st = Store(Path(d))
    st.save([fresh2[0].row()])
    st.save([fresh2[1].row()])
    u, t = st.seen()
    assert len(u) == 2
    import csv
    latest = list(csv.reader(open(Path(d) / "latest.csv", encoding="utf-8")))
    allr = list(csv.reader(open(Path(d) / "signals.csv", encoding="utf-8")))
    assert latest[0] == HEADER and len(latest) == 2 and len(allr) == 3
    again = dedupe(dup, u, t)
    assert again == []
print("store tests passed")
