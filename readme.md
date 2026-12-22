# API Hari Libur Indonesia — GitHub Pages Edition

Static JSON API hari libur Indonesia, di-hosting gratis di **GitHub Pages**.
Ini port static dari [aplikasi Deno + Hono asli](https://github.com/radyakaze/api-hari-libur)
(masih ada di branch `main` repo ini) — sumber data sama: [tanggalans.com](https://www.tanggalans.com/).

## Kenapa static?

GitHub Pages tidak bisa menjalankan Deno/Hono, jadi endpoint dinamis diubah jadi
file JSON pra-generate per tahun/bulan/tanggal, di-regenerate dari folder
`docs/` di branch `main` — update data bisa manual (`python3 generate.py --out docs`) atau
diotomasi lewat cron (lihat `workflow-disabled/` untuk versi GitHub Actions).

## Endpoint

Base URL: `https://muslikh.github.io/api-hari-libur`

| Path | Isi |
|---|---|
| `/api/index.json` | metadata (daftar tahun + status hari ini) |
| `/api/{tahun}.json` | semua hari libur setahun |
| `/api/{tahun}/{bulan}.json` | filter per bulan (`01`–`12`) |
| `/api/{tahun}/{bulan}/{tanggal}.json` | status satu hari |
| `/api/latest.json` | status hari ini (dibuat ulang tiap hari) |

Bentuk respons mengikuti API asli:

```json
// /api/{tahun}.json
[{"date":"2026-01-01","name":"Tahun Baru 2026 Masehi","is_national_holiday":true}]

// /api/{tahun}/{bulan}/{tanggal}.json
{"date":"2026-01-01","is_holiday":true,"is_national_holiday":true,"holiday_list":["Tahun Baru 2026 Masehi"]}
```

Catatan: `/api/today` dan `/api/tomorrow` versi dinamis diganti `/api/latest.json`
(hari ini) — untuk besok, hitung dari tanggal hari ini, atau pakai endpoint tanggal langsung.

## Regenerate manual

```bash
python3 generate.py --years 2024 2025 2026 2027 --out site
```

## Develop (aplikasi Deno asli)

```bash
deno task dev   # http://localhost:8000
```

## License

MIT — lihat [LICENSE](LICENSE).
