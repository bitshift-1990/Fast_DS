# Fast_DS

A **local, privacy-first helper** for **FAST-DS 2026** and **Schedule FA (Table A2)** foreign-asset CSV preparation. Download it, open `index.html` in any browser, and generate portal-ready files—no servers, accounts, or uploads of your personal data to third-party sites.

## Who This Is For
Indian resident taxpayers (ROR) who held foreign custodial/brokerage accounts (e.g., US brokers, RSU/ESPP accounts) during the calendar year ending **31 December 2025** and want to avoid silent CSV upload rejections on the Income Tax e-Filing portal.

## Official Income Tax & CBDT Links
- [Income Tax e-Filing Portal](https://www.incometax.gov.in/iec/foportal/) — login, return filing, AIS/26AS, and FAST-DS disclosures
- [e-Filing Help & Support Center](https://www.incometax.gov.in/iec/foportal/help) — FAQs, manuals, and FAST-DS guidance
- [Offline Utility & Schema Downloads](https://www.incometax.gov.in/iec/foportal/downloads) — official ITR utilities and validation rules
- [Offline Utility User Manual](https://www.incometax.gov.in/iec/foportal/help/offline-utility) — JSON import/export steps
- [CBDT / Portal News & Notifications](https://www.incometax.gov.in/iec/foportal/latest-news) — circulars and rule updates

## What's Inside
- `index.html` — Plain-English local web app (SBI TTBR converter, account builder, CSV export)
- `fast_ds_cli.py` — Pure Python standard-library CLI for Table A2 CSV generation
- `requirements.txt` — Optional Python dependencies (none required for core CLI)
- `.gitignore` — Ignores local tax PDFs/JSONs/CSVs so secrets aren't committed
- `LICENSE` — MIT License

## How to Use
### 1. Browser (No Install)
1. Download/unzip `Fast_DS`.
2. Double-click `index.html` (works offline in Chrome, Edge, Safari, or Firefox).
3. Enter your SBI TTBR rates, add each account (one row per account/income nature), and download `Schedule_FA_Table_A2_Upload.csv`.
4. On the e-Filing portal, clear any half-filled Table A2 row first, then click **Upload CSV**.

### 2. Python CLI

Requires **Python 3.9 or later**.

```bash
python3 fast_ds_cli.py --help
python3 fast_ds_cli.py generate-a2 --input accounts.json --out schedule_fa_a2.csv
```

`accounts.json` must be an array of account objects. Each entry may supply balances as pre-converted INR (`peak_inr` / `closing_inr`) or in USD (`peak_usd` / `closing_usd`) — the CLI converts using `--peak-rate` / `--close-rate`. Run `python3 fast_ds_cli.py generate-a2 --help` for the full field list.

## Common Portal Gotchas Handled
- **Commas break uploads:** Commas in bank names or addresses are stripped automatically.
- **Internal codes vs. labels:** Uses `OWNER` / `BENEFICIAL_OWNER` / `BENIFICIARY` and `N` / `D` / `I` / `S` / `O`. Note: `BENIFICIARY` (missing an 'E') is the **portal's exact required spelling** — using the correct spelling `BENEFICIARY` will fail validation.
- **Date format:** Enforces `YYYY-MM-DD`.
- **Header match:** Preserves the downloaded portal template header.

## Disclaimer
Clerical helper only—not tax or legal advice. Always cross-check exchange rates (Rule 115 / SBI TTBR), broker statements, and final portal previews.
