#!/usr/bin/env python3
"""Validate selected numeric columns and write a clean CSV for clustering."""
import argparse
from pathlib import Path
import pandas as pd

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--features", required=True,
                        help="Comma-separated exact numeric column names")
    args = parser.parse_args()

    features = [x.strip() for x in args.features.split(",") if x.strip()]
    if len(features) < 2:
        raise SystemExit("Select at least two numeric features.")

    df = pd.read_csv(args.input, low_memory=False)
    missing = [c for c in features if c not in df.columns]
    if missing:
        raise SystemExit(
            f"Columns not found: {missing}\nAvailable columns: {df.columns.tolist()}"
        )

    before = len(df)
    for col in features:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    cleaned = df.dropna(subset=features).copy()
    if cleaned.empty:
        raise SystemExit("No rows remain after numeric conversion and missing-value removal.")

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)
    print(f"Rows read: {before}")
    print(f"Rows retained: {len(cleaned)}")
    print(f"Rows removed: {before - len(cleaned)}")
    print(f"Features: {features}")
    print(f"Cleaned CSV: {args.output}")

if __name__ == "__main__":
    main()
