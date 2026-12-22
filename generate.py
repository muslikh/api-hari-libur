#!/usr/bin/env python3
"""generate.py — build static JSON API for Indonesian holidays (GitHub Pages edition).

Port of radyakaze/api-hari-libur (Deno + Hono, scrapes tanggalans.com) to a
static site: same data source, same response shape, pre-generated per
year/month/day so GitHub Pages can serve it.

Output (site/):
  api/index.json                    -> {generated_at, source, years: [...]}
  api/{year}.json                   -> full-year array [{date, name, is_national_holiday}]
  api/{year}/{month}.json           -> month-filtered array
  api/{year}/{month}/{day}.json     -> {date, is_holiday, is_national_holiday, holiday_list}
  api/latest.json                   -> same shape as the original /api/today (regenerated daily)

usage: python3 generate.py [--years 2024 2025 2026 2027] [--out site]
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request

BASE = "https://tanggalans.com/kalender-{year}"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36")
MONTHS = {
    "januari": 1, "februari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6,
    "juli": 7, "agustus": 8, "september": 9, "oktober": 10, "november": 11,
    "desember": 12,
}
BLOCK_RE = re.compile(
    r'<div class="kalender-indo[^"]*">.*?kal-title-link[^>]*>([^<]+)</a>.*?</div>', re.S)
LIST_RE = re.compile(r'<li><span class="kal-libur-day">([^<]+)</span>\s*([^<]+?)\s*</li>')


def fetch_year(year: int) -> list[dict]:
    url = BASE.format(year=year)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", errors="replace")
    out = []
    starts = [m.start() for m in re.finditer(r'<div class="kalender-indo', html)]
    chunks = [html[a:b] for a, b in zip(starts, starts[1:] + [len(html)])]
    for chunk in chunks:
        title_m = re.search(r'kal-title-link[^>]*>([^<]+)<', chunk)
        if not title_m:
            continue
        parts = title_m.group(1).strip().split()  # e.g. "Januari 2026"
        if len(parts) < 2:
            continue
        month = MONTHS.get(parts[0].lower())
        if not month:
            continue
        for day_txt, name in LIST_RE.findall(chunk):
            day_txt, name = day_txt.strip(), name.strip()
            if not day_txt or not name:
                continue
            if "-" in day_txt:
                a, b = day_txt.split("-", 1)
                if a.isdigit() and b.isdigit():
                    for d in range(int(a), int(b) + 1):
                        out.append(_mk(parts[1], month, d, name))
            elif day_txt.isdigit():
                out.append(_mk(parts[1], month, int(day_txt), name))
    return out


def _mk(y, month, day, name):
    return {
        "date": f"{int(y):04d}-{month:02d}-{day:02d}",
        "name": name,
        "is_national_holiday": "cuti bersama" not in name.lower(),
    }


def build(years, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    api = os.path.join(out_dir, "api")
    index = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S+07:00"),
             "source": "https://tanggalans.com",
             "years": []}
    for year in years:
        try:
            holidays = fetch_year(year)
        except Exception as e:
            print(f"[warn] {year}: {e}", file=sys.stderr)
            continue
        holidays.sort(key=lambda h: h["date"])
        if not holidays:
            print(f"[warn] {year}: 0 holiday, skip", file=sys.stderr)
            continue
        index["years"].append(year)
        ydir = os.path.join(api, str(year))
        os.makedirs(ydir, exist_ok=True)
        _write(os.path.join(api, f"{year}.json"), holidays)
        by_month: dict[int, list] = {}
        for h in holidays:
            m = int(h["date"][5:7])
            by_month.setdefault(m, []).append(h)
        for m, items in by_month.items():
            _write(os.path.join(ydir, f"{m:02d}.json"), items)
            mdir = os.path.join(ydir, f"{m:02d}")
            os.makedirs(mdir, exist_ok=True)
            for d in range(1, 32):
                day_items = [h for h in items if int(h["date"][8:10]) == d]
                _write(os.path.join(mdir, f"{d:02d}.json"), day_response(f"{year}-{m:02d}-{d:02d}", day_items))
        print(f"[ok] {year}: {len(holidays)} holiday, {len(by_month)} bulan")
    now_jkt = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
    latest = day_response(now_jkt.strftime("%Y-%m-%d"),
                          _find_day(index["years"], now_jkt))
    _write(os.path.join(api, "latest.json"), latest)
    index["today"] = latest
    _write(os.path.join(api, "index.json"), index)


def _find_day(years, when):
    y = when.year
    if y not in years:
        return []
    try:
        return [h for h in fetch_year(y) if h["date"] == when.strftime("%Y-%m-%d")]
    except Exception:
        return []


def day_response(date_str, items):
    return {
        "date": date_str,
        "is_holiday": len(items) > 0,
        "is_national_holiday": any(h["is_national_holiday"] for h in items),
        "holiday_list": [h["name"] for h in items],
    }


def _write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", type=int, nargs="+",
                    default=sorted({dt.date.today().year + d for d in (-2, -1, 0, 1)}))
    ap.add_argument("--out", default="site")
    a = ap.parse_args()
    build(a.years, a.out)
