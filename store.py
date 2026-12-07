import csv
from pathlib import Path

from collectors.common import norm

HEADER = ["Toplanma tarihi", "Kaynak", "Sinyal türü", "Firma", "Başlık", "Özet", "URL", "Bölge", "Anahtar kelime", "Durum", "Lead ID"]


class Store:
    def __init__(self, folder: Path):
        self.folder = folder
        self.folder.mkdir(parents=True, exist_ok=True)
        self.all_path = folder / "signals.csv"
        self.latest_path = folder / "latest.csv"

    def _read(self, path: Path):
        if not path.exists():
            return []
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        return rows[1:] if rows and rows[0] == HEADER else rows

    def seen(self):
        rows = self._read(self.all_path)
        urls = {norm(r[6]) for r in rows if len(r) > 6 and r[6]}
        titles = {norm(r[3] + " " + r[4])[:120] for r in rows if len(r) > 4}
        return urls, titles

    def save(self, rows: list):
        new_file = not self.all_path.exists()
        with self.all_path.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(HEADER)
            w.writerows(rows)
        with self.latest_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            w.writerows(rows)
