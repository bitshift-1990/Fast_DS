# Fast_DS

Offline-first **FAST-DS 2026** & **Schedule FA (ITR-2)** compliance helper.
Runs 100% locally—no data leaves your machine.

## Features
- **Local Web App (`index.html`)**: Download and open directly in any browser (no server needed).
  - FAST-DS 2026 eligibility & fee/tax estimator
  - Schedule FA Table A2 CSV generator (portal-compliant codes, `YYYY-MM-DD`, comma-free)
  - Foreign-currency to INR converter (custom SBI TTBR rates)
- **Python CLI (`fast_ds_cli.py`)**: Scriptable CSV generator & validator for Table A2.

## Quick Start
### Option 1: Browser (Zero Setup)
Download the repo and double-click `index.html`.

### Option 2: Python CLI
```bash
python3 fast_ds_cli.py --help
python3 fast_ds_cli.py generate-a2 --out schedule_fa_a2.csv
```

## Disclaimer
For informational and clerical convenience only. Verify figures against official broker statements, SBI TTBR rates, and the Income Tax e-Filing portal.
