# asp-leadgen

ASP Otomasyon için ücretsiz sinyal toplayıcı. 2 günde bir GitHub Actions'ta çalışır, yeni fabrika ve yatırım haberlerini (Google News RSS, KAP haberleri dahil) ve otomasyon/OPC/MES/SCADA iş ilanlarını (Indeed, Google Jobs) toplar, tekrarları ayıklar ve `data/signals.csv` dosyasına ekler. `data/latest.csv` sadece son çalışmanın yeni satırlarını içerir.

Claude'un "ASP lead tarama" görevi bu dosyayı okur, satırları "ASP SDR CRM" tablosunun Sinyaller sekmesine aktarır, puanlar ve uygun olanları Leads'e taşır. Google anahtarı veya ek ayar gerekmez.

## Akış

```
GitHub Actions 05:17  →  data/signals.csv  →  Claude görevi 07:45  →  Sinyaller, Leads, Kişiler
```

## Ayarlar

Anahtar kelimeler, bölgeler, ilan aramaları ve filtreler `config.yaml` içinde.

## Elle çalıştırma

Actions → "Sinyal toplama" → Run workflow.

## Yerel deneme

```
pip install -r requirements.txt
python main.py --dry-run --only news
python tests/test_offline.py
```
