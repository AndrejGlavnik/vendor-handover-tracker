#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vendor_handover_tracker import build_report, evaluate_handover


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an analytics vendor handover report.")
    parser.add_argument("--input", required=True, help="CSV handover register.")
    parser.add_argument("--out", required=True, help="Markdown output path.")
    parser.add_argument("--today", default=date.today().isoformat(), help="Review date in YYYY-MM-DD format.")
    args = parser.parse_args()

    items = pd.read_csv(args.input)
    review_date = date.fromisoformat(args.today)
    findings = evaluate_handover(items, review_date)
    report = build_report(items, findings, review_date)

    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Wrote {output_path} with {len(findings)} finding(s).")


if __name__ == "__main__":
    main()
