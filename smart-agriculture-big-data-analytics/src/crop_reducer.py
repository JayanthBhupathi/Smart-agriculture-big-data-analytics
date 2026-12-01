#!/usr/bin/env python3
"""Hadoop Streaming reducer: sum production values by crop."""
import sys

current_crop = None
total = 0.0

for line in sys.stdin:
    line = line.rstrip("\n")
    try:
        crop, value = line.rsplit("\t", 1)
        value = float(value)
    except ValueError:
        continue

    if current_crop is not None and crop != current_crop:
        print(f"{current_crop}\t{total:.6f}")
        total = 0.0

    current_crop = crop
    total += value

if current_crop is not None:
    print(f"{current_crop}\t{total:.6f}")
