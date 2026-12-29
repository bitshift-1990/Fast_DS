#!/usr/bin/env python3
"""CLI helper for FAST-DS 2026 & Schedule FA (Table A2) CSV generation."""
import argparse, csv, re
from pathlib import Path

A2_HEADER = [
    "Country/Region name","Country Name and Code","Name of financial institution",
    "Address of financial institution","ZIP Code","Account Number","Status",
    "Account opening date","Peak Balance During the Period","Closing balance",
    "Nature of Amount","Amount",
]

def clean_text(s: str) -> str:
    return re.sub(r'[,"]+', " ", s).strip()

def generate_a2_csv(rows: list[dict], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8", newline="") as f:
        f.write(",".join(f'"{h}"' for h in A2_HEADER) + ",\n")
        for r in rows:
            f.write(",".join([
                clean_text(r.get("country_name", "UNITED STATES OF AMERICA")),
                str(r.get("country_code", "2")),
                clean_text(r["institution"]), clean_text(r["address"]),
                str(r["zip_code"])[:8], clean_text(r["account_number"]),
                r["status"].upper(), r["opening_date"],
                str(round(float(r["peak_inr"]))), str(round(float(r["closing_inr"]))),
                r["nature"].upper(), str(round(float(r.get("amount_inr", 0)))),
            ]) + "\n")

def main() -> None:
    p = argparse.ArgumentParser(description="Fast_DS CLI Helper")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate-a2")
    g.add_argument("--out", default="schedule_fa_a2.csv")
    g.add_argument("--peak-rate", type=float, default=90.60)
    g.add_argument("--close-rate", type=float, default=89.47)
    args = p.parse_args()
    generate_a2_csv([{
        "country_name": "UNITED STATES OF AMERICA", "country_code": "2",
        "institution": "Morgan Stanley Smith Barney LLC",
        "address": "1 New York Plaza 40th Floor New York NY", "zip_code": "10004",
        "account_number": "XXX-XXXXXX-XXX", "status": "OWNER",
        "opening_date": "2023-09-01",
        "peak_inr": round(10.0 * args.peak_rate), "closing_inr": round(10.0 * args.close_rate),
        "nature": "N", "amount_inr": 0,
    }], Path(args.out))
    print(f"Wrote {args.out}")

if __name__ == "__main__":
    main()
