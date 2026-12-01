#!/usr/bin/env python3
"""Hadoop Streaming mapper: emit crop<TAB>production for each CSV row."""
import csv
import sys

reader = csv.DictReader(sys.stdin)
if not reader.fieldnames:
    sys.exit(0)

# Expected input column names: crop and production.
for row in reader:
    crop = (row.get("crop") or "").strip()
    raw_value = (row.get("production") or "").strip()
    if not crop or not raw_value:
        continue
    try:
        production = float(raw_value.replace(",", ""))
    except ValueError:
        continue
    print(f"{crop}\t{production}")
