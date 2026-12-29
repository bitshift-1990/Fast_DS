#!/usr/bin/env python3
"""CLI helper for FAST-DS 2026 & Schedule FA (Table A2) CSV generation.

Requires Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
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

REQUIRED_KEYS = {
    "institution", "address", "zip_code", "account_number",
    "status", "opening_date", "peak_inr", "closing_inr", "nature",
}

VALID_STATUSES = {"OWNER", "BENEFICIAL_OWNER", "BENIFICIARY"}
VALID_NATURES  = {"N", "D", "I", "S", "O"}
DATE_RE        = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def clean_text(s: str) -> str:
    """Strip characters that break portal CSV parsing (commas and double-quotes)."""
    return re.sub(r'[,"]+', " ", s).strip()


def validate_row(row: dict, index: int) -> list[str]:
    """Return a list of human-readable error strings for a single row dict."""
    errors: list[str] = []
    missing = REQUIRED_KEYS - row.keys()
    if missing:
        errors.append(f"Row {index}: missing required keys: {', '.join(sorted(missing))}")
        return errors  # can't validate further without required keys

    status = str(row["status"]).upper()
    if status not in VALID_STATUSES:
        errors.append(f"Row {index}: invalid status '{row['status']}' — expected one of {VALID_STATUSES}")

    nature = str(row["nature"]).upper()
    if nature not in VALID_NATURES:
        errors.append(f"Row {index}: invalid nature '{row['nature']}' — expected one of {VALID_NATURES}")

    if not DATE_RE.match(str(row["opening_date"])):
        errors.append(f"Row {index}: opening_date '{row['opening_date']}' must be YYYY-MM-DD")

    for field in ("peak_inr", "closing_inr"):
        try:
            float(row[field])
        except (TypeError, ValueError):
            errors.append(f"Row {index}: '{field}' must be a number, got '{row[field]}'")

    return errors


def generate_a2_csv(rows: list[dict], out_path: Path) -> None:
    """Write rows to a portal-compatible Schedule FA Table A2 CSV.

    Uses csv.writer for RFC 4180-compliant quoting so both header
    and data fields are consistently quoted.
    """
    with out_path.open("w", encoding="utf-8", newline="") as f:
        # Quote all fields (QUOTE_ALL) so the output is consistent with the
        # portal's downloaded template, which quotes every header field.
        # Append an empty field to reproduce the portal's trailing comma.
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerow(A2_HEADER + [""])
        for r in rows:
            writer.writerow([
                clean_text(r.get("country_name", "UNITED STATES OF AMERICA")),
                str(r.get("country_code", "2")),
                clean_text(r["institution"]),
                clean_text(r["address"]),
                str(r["zip_code"])[:8],
                clean_text(r["account_number"]),
                str(r["status"]).upper(),
                r["opening_date"],
                str(round(float(r["peak_inr"]))),
                str(round(float(r["closing_inr"]))),
                str(r["nature"]).upper(),
                str(round(float(r.get("amount_inr", 0)))),
            ])


def load_input(input_path: Path, peak_rate: float, close_rate: float) -> list[dict]:
    """Load account rows from a JSON file.

    Each object in the JSON array must supply the required fields.
    USD-denominated fields (peak_usd, closing_usd) are converted to INR
    using the supplied rates when the INR fields are absent.

    Example JSON structure::

        [
          {
            "institution": "Morgan Stanley Smith Barney LLC",
            "address": "1 New York Plaza 40th Floor New York NY",
            "zip_code": "10004",
            "account_number": "123-456789-012",
            "status": "OWNER",
            "opening_date": "2023-09-01",
            "peak_usd": 1500.00,
            "closing_usd": 1200.00,
            "nature": "N",
            "amount_inr": 0
          }
        ]
    """
    try:
        raw = json.loads(input_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"Error: could not parse JSON in '{input_path}': {exc}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(raw, list):
        print("Error: JSON input must be an array of account objects.", file=sys.stderr)
        sys.exit(1)

    rows: list[dict] = []
    for i, item in enumerate(raw, start=1):
        row = dict(item)
        # Convert USD → INR when INR fields are not supplied directly
        if "peak_inr" not in row and "peak_usd" in row:
            row["peak_inr"] = float(row["peak_usd"]) * peak_rate
        if "closing_inr" not in row and "closing_usd" in row:
            row["closing_inr"] = float(row["closing_usd"]) * close_rate
        rows.append(row)

    return rows


def cmd_generate_a2(args: argparse.Namespace) -> None:
    if args.input:
        rows = load_input(Path(args.input), args.peak_rate, args.close_rate)
    else:
        # Demo row — clearly labelled as placeholder data
        print(
            "Warning: no --input file supplied. Writing a placeholder row.\n"
            "         Use --input accounts.json to generate real output.\n"
            "         Run with --help for the expected JSON format.",
            file=sys.stderr,
        )
        rows = [{
            "country_name": "UNITED STATES OF AMERICA",
            "country_code": "2",
            "institution": "PLACEHOLDER — replace with real institution",
            "address": "PLACEHOLDER — replace with real address",
            "zip_code": "00000",
            "account_number": "XXX-XXXXXX-XXX",
            "status": "OWNER",
            "opening_date": "2023-09-01",
            "peak_inr": round(10.0 * args.peak_rate),
            "closing_inr": round(10.0 * args.close_rate),
            "nature": "N",
            "amount_inr": 0,
        }]

    # Validate all rows before writing anything
    all_errors: list[str] = []
    for i, row in enumerate(rows, start=1):
        all_errors.extend(validate_row(row, i))

    if all_errors:
        print("Validation errors — no file written:", file=sys.stderr)
        for err in all_errors:
            print(f"  {err}", file=sys.stderr)
        sys.exit(1)

    out_path = Path(args.out)
    generate_a2_csv(rows, out_path)
    print(f"Wrote {len(rows)} row(s) to {out_path}")


def main() -> None:
    p = argparse.ArgumentParser(
        description=(
            "Fast_DS CLI — Schedule FA Table A2 CSV generator.\n\n"
            "Quick start:\n"
            "  python3 fast_ds_cli.py generate-a2 --input accounts.json\n\n"
            "accounts.json must be a JSON array. Each object may use either\n"
            "pre-converted INR values (peak_inr / closing_inr) or USD values\n"
            "(peak_usd / closing_usd) which are multiplied by --peak-rate /\n"
            "--close-rate respectively.\n\n"
            "Required fields per object:\n"
            "  institution, address, zip_code, account_number,\n"
            "  status (OWNER | BENEFICIAL_OWNER | BENIFICIARY),\n"
            "  opening_date (YYYY-MM-DD),\n"
            "  peak_inr OR peak_usd,\n"
            "  closing_inr OR closing_usd,\n"
            "  nature (N | D | I | S | O)\n\n"
            "Optional fields:\n"
            "  country_name (default: UNITED STATES OF AMERICA),\n"
            "  country_code (default: 2),\n"
            "  amount_inr   (default: 0)"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser(
        "generate-a2",
        help="Generate Schedule FA Table A2 CSV",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    g.add_argument(
        "--input", "-i",
        metavar="FILE",
        help="Path to a JSON file containing an array of account objects (see --help for format).",
    )
    g.add_argument(
        "--out", "-o",
        default="schedule_fa_a2.csv",
        metavar="FILE",
        help="Output CSV path (default: schedule_fa_a2.csv).",
    )
    g.add_argument(
        "--peak-rate",
        type=float,
        default=90.60,
        metavar="RATE",
        help="SBI TTBR peak rate INR/USD used when peak_usd is supplied (default: 90.60).",
    )
    g.add_argument(
        "--close-rate",
        type=float,
        default=89.47,
        metavar="RATE",
        help="SBI TTBR closing rate INR/USD used when closing_usd is supplied (default: 89.47).",
    )

    args = p.parse_args()
    if args.cmd == "generate-a2":
        cmd_generate_a2(args)


if __name__ == "__main__":
    main()
