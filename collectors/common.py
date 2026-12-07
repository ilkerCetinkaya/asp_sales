import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta

TZ = timezone(timedelta(hours=3))


def today() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%d")


def norm(text: str) -> str:
    text = (text or "").casefold()
    text = text.replace("ı", "i").replace("ş", "s").replace("ğ", "g").replace("ç", "c").replace("ö", "o").replace("ü", "u")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text)).strip()


def contains_any(text: str, words) -> bool:
    t = norm(text)
    return any(norm(w) in t for w in words)


@dataclass
class Signal:
    source: str
    kind: str
    company: str
    title: str
    summary: str
    url: str
    region: str
    keyword: str
    collected: str = field(default_factory=today)

    def key(self) -> str:
        return norm(self.url) or norm(self.title)

    def title_key(self) -> str:
        return norm(self.company + " " + self.title)[:120]

    def row(self) -> list:
        return [
            self.collected,
            self.source,
            self.kind,
            self.company,
            self.title[:300],
            self.summary[:500],
            self.url,
            self.region,
            self.keyword,
            "İşlenmedi",
            "",
        ]
