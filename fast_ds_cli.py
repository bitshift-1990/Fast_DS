#!/usr/bin/env python3
"""CLI helper for FAST-DS 2026 & Schedule FA (Table A2) CSV generation."""

import argparse
import csv
import re
from pathlib import Path

A2_HEADER = [
    "Country/Region name",
    "Country Name and Code",
    "Name of financial institution",
    "Address of financial institution",
    "ZIP Code",
    "Account Number",
    "Status",
    "Account opening date",
    "Peak Balance During the Period",
    "Closing balance",
    "Nature of Amount",
    "Amount",
]

VALID_STATUS = {"OWNER", "BENEFICIAL_OWNER", "BENIFICIARY"}
VALID_NATURE = {"I", "D", "S", "O", "N"}


def clean_text(s: str) -> str:
    """Strip commas and quotes because the e-Filing CSV parser splits naively."""
    return re.sub(r'[,"]+', " ", s).strip()


def validate_date(d: str) -> str:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
        raise ValueError(f"Date must be YYYY-MM-DD, got: {d}")
    return d


def generate_a2_csv(rows: list[dict], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        f.write(",".join(f'"{h}"' for h in A2_HEADER) + ",\n")
        for r in rows:
            status = r["status"].upper()
            nature = r["nature"].upper()
            if status not in VALID_STATUS:
                raise ValueError(f"Invalid status: {status}")
            if nature not in VALID_NATURE:
                raise ValueError(f"Invalid nature: {nature}")
            row = [
                clean_text(r.get("country_name", "UNITED STATES OF AMERICA")),
                str(r.get("country_code", "2")),
                clean_text(r["institution"]),
                clean_text(r["address"]),
                str(r["zip_code"])[:8],
                clean_text(r["account_number"]),
                status,
                validate_date(r["opening_date"]),
                str(round(float(r["peak_inr"]))),
                str(round(float(r["closing_inr"]))),
                nature,
                str(round(float(r.get("amount_inr", 0)))),
            ]
            f.write(",".join(row) + "\n")


def cmd_sample(args: argparse.Namespace) -> None:
    sample_rows = [
        {
            "country_name": "UNITED STATES OF AMERICA",
            "country_code": "2",
            "institution": "Morgan Stanley Smith Barney LLC",
            "address": "1 New York Plaza 40th Floor New York NY",
            "zip_code": "10004",
            "account_number": "XXX-XXXXXX-XXX",
            "status": "OWNER",
            "opening_date": "2023-09-01",
            "peak_inr": round(10.0 * args.peak_rate),
            "closing_inr": round(10.0 * args.close_rate),
            "nature": "N",
            "amount_inr": 0,
        }
    ]
    out = Path(args.out)
    generate_a2_csv(sample_rows, out)
    print(f"Wrote sample Table A2 CSV to {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fast_DS CLI Helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("generate-a2", help="Generate sample portal-ready Table A2 CSV")
    p.add_argument("--out", default="schedule_fa_a2.csv", help="Output CSV path")
    p.add_argument("--peak-rate", type=float, default=90.60, help="Peak SBI TTBR rate")
    p.add_argument("--close-rate", type=float, default=89.47, help="Closing SBI TTBR rate")
    p.set_defaults(func=cmd_sample)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
