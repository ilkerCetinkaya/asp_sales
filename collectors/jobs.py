import time

from .common import Signal, contains_any


def rows_from_df(df, search, must, exclude_companies):
    out = []
    if df is None or len(df) == 0:
        return out
    for _, r in df.iterrows():
        company = str(r.get("company") or "").strip()
        title = str(r.get("title") or "").strip()
        desc = str(r.get("description") or "")
        if not company or company.lower() == "nan":
            continue
        if contains_any(company, exclude_companies):
            continue
        if must and not contains_any(f"{title} {desc[:3000]}", must):
            continue
        loc = str(r.get("location") or "")
        snippet = " ".join(desc.split())[:400]
        out.append(
            Signal(
                source=f"İş ilanı / {r.get('site', '')}",
                kind="İş ilanı",
                company=company,
                title=f"{title} ({loc})" if loc and loc != "nan" else title,
                summary=snippet,
                url=str(r.get("job_url") or ""),
                region=search.get("location", ""),
                keyword=search["term"],
            )
        )
    return out


def collect(cfg) -> list:
    from jobspy import scrape_jobs

    jc = cfg.get("jobs", {})
    signals = []
    for s in jc.get("searches", []):
        try:
            df = scrape_jobs(
                site_name=jc.get("sites", ["indeed", "google"]),
                search_term=s["term"],
                google_search_term=f'{s["term"]} jobs in {s["location"]} since 3 days',
                location=s["location"],
                country_indeed=s["country"],
                results_wanted=jc.get("results_per_search", 20),
                hours_old=jc.get("hours_old", 72),
                description_format="markdown",
                verbose=0,
            )
            signals += rows_from_df(df, s, cfg.get("jobs_must_match"), cfg.get("jobs_exclude_companies", []))
        except Exception as exc:
            print(f"jobs error [{s['term']} / {s['location']}]: {exc}")
        time.sleep(4)
    return signals
