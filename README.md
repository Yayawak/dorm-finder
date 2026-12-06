# Bangkok Dorm Map — หาหอจากค่าใช้ชีวิตจริง

A personal decision tool I built to pick my first-job dorm in Bangkok.
Listing sites only filter by **rent**. This map ranks 242 dorms by what they **really cost me each month** — rent, electricity and water, commuting on the days I go to the office, laundry — and checks the result against my salary, savings goal and the cash I have before my first paycheck.

> เครื่องมือที่ทำขึ้นเองเพื่อเลือกหอตอนเริ่มงานแรกในกรุงเทพ เว็บประกาศกรองได้แค่ค่าเช่า แต่แผนที่นี้จัดอันดับหอ 242 แห่งตาม "ค่าที่พักจริงต่อเดือน" (ค่าเช่า + ไฟน้ำ + ค่าเดินทางตามวันเข้าออฟฟิศ + ซักผ้า) แล้วเทียบกับเงินเดือน เป้าออม และเงินที่มีก่อนเงินเดือนแรกออก

![Map overview](docs/screenshots/s1-map.jpg)

## Why

Moving to Bangkok for a first job, I had ~240 candidate dorms across 11 zones in spreadsheets. A 4,500-baht room 6 km away can cost more than a 6,000-baht room you can walk from, and the move-in cash (deposit + advance + booking fee) decides whether you make it to the first salary. Spreadsheets couldn't show that on a map, so I built one.

## Features

| | |
|---|---|
| **True monthly cost** per dorm: rent + utilities (dorm's own rate × usage) + commute + laundry | **Savings check**: every pin is filled/hollow by whether it still meets the savings goal |
| **Commute model**: BTS/MRT fare by stations (new 17–45 THB scheme), walk / motorbike-taxi legs, or own motorbike (road km × fuel) | **6-month cash-flow simulation**: deposit, advance, booking fee, first paycheck date |
| **Weighted score (0–100)**: price, travel time, looks, my reviews + checklist, online reviews — weights adjustable | **Top 5**, **compare up to 4** dorms with "wins per row" |
| **Contact pipeline** (not contacted → messaged → replied → full → booked) with overdue flags | **14 questions to ask** each dorm, copy-ready for LINE |
| Favourites, my own multi-criteria reviews, filters remembered between sessions | Zones, rent slider, search, hide/show full or low-rated dorms |

<table>
<tr><td><img src="docs/screenshots/s2-drawer.jpg" alt="Dorm detail with cost breakdown"></td><td><img src="docs/screenshots/s3-top5.jpg" alt="Top 5 and money settings"></td></tr>
<tr><td><img src="docs/screenshots/s4-compare.jpg" alt="Compare table"></td><td><img src="docs/screenshots/s5-pipeline.jpg" alt="Contact pipeline"></td></tr>
</table>

## How it works

- **Single-page app, no framework**: one `index.html` (vanilla JS + CSS) with **d3** for the map. Fast to iterate, zero build step.
- **Self-drawn base map**: the first version ran in a sandbox that blocked map tiles, so the river, main roads, parks and BTS/MRT lines are drawn as SVG from **OpenStreetMap** data (Overpass API) in `base.json`. Zoom up to 400×, label collision hiding, zone hulls, distance rings.
- **Data pipeline**: spreadsheet research (`.ods`) → `scripts/parse2.py` → `scripts/build.py` merges coordinates (`scripts/geo.txt`, taken from each listing's location) → `app/dorms.json`.
- **Cost & score engine** in the page: everything recalculates instantly when a weight, goal or commute mode changes.
- **Local persistence**: `app/serve.py` is a small threaded Python server that saves favourites, reviews, contact status and settings to `state.json`; opened as a static site it falls back to `localStorage`.

## Run it

```bash
cd app
python3 serve.py          # http://localhost:8000, saves state to state.json
# or any static server:
python3 -m http.server    # state saved in the browser instead
```

## About the data

`app/dorms.json` is a **demo dataset**: dorm names, locations, prices and facts from public listings plus my own notes and scores. Phone numbers, LINE IDs and personal notes are removed. Room photos are not stored in this repo: `app/photos.json` lists image URLs and the browser loads them straight from the original listing, and each dorm links back to that listing. The money plan in the page is an example profile, not real personal figures.

## What I'd build next

See [docs/FUTURE.md](docs/FUTURE.md) — turning this into a tool anyone can use by entering their own centre point and life conditions.

---

Built iteratively with an AI coding assistant (Claude) as pair programmer; product decisions, research and data are my own.
