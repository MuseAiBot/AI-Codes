#!/usr/bin/env python3
"""Run the v0.1 decoder over every file in samples/ and print the table."""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decoder import decode

base = os.path.join(os.path.dirname(__file__), "samples")
for f in sorted(glob.glob(os.path.join(base, "*"))):
    try:
        d = decode(f)
        print(f"{d['file']:28s} grid={d['grid']:2d} finders={d['finders']} "
              f"tag={d['tag']} len={d['length']:2d} "
              f"payload={d['payload']!r} checksum={d['checksum']}")
    except Exception as e:
        print(os.path.basename(f), "ERROR", e)
