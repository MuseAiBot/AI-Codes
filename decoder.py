#!/usr/bin/env python3
"""AI Codes v0.1 - coarse-grid decoder (ROUGH DRAFT).

Reads the bit grid by sampling the center of each cell, auto-detects the
grid size (16 or 10) by finder-pattern match, parses the header, and verifies
the XOR checksum. See SPEC-DRAFT.md for the full format.
"""
from PIL import Image
import numpy as np
import os


def finder_cells(grid):
    cells = set()
    for (r0, c0) in [(0, 0), (0, grid - 3), (grid - 3, 0)]:
        for r in range(r0, r0 + 3):
            for c in range(c0, c0 + 3):
                cells.add((r, c))
    return cells


def expected_finder(r, c, grid):
    for (r0, c0) in [(0, 0), (0, grid - 3), (grid - 3, 0)]:
        if r0 <= r < r0 + 3 and c0 <= c < c0 + 3:
            return 0 if (r == r0 + 1 and c == c0 + 1) else 1
    return None


def read_grid(img, grid):
    a = np.array(img.convert("L"), dtype=np.float32)
    size = a.shape[0]
    unit = size / (grid + 2)  # grid + 1-cell quiet zone each side
    bits = {}
    for r in range(grid):
        for c in range(grid):
            x0 = int(unit * (c + 1) + unit * 0.25)
            x1 = int(unit * (c + 2) - unit * 0.25)
            y0 = int(unit * (r + 1) + unit * 0.25)
            y1 = int(unit * (r + 2) - unit * 0.25)
            region = a[y0:y1, x0:x1]
            bits[(r, c)] = 1 if region.mean() < 128 else 0
    return bits


def decode(path):
    img = Image.open(path)
    best = None
    for grid in (16, 10):
        bits = read_grid(img, grid)
        ok = sum(1 for (r, c) in finder_cells(grid)
                 if bits[(r, c)] == expected_finder(r, c, grid))
        total = len(finder_cells(grid))
        if best is None or ok > best[0]:
            best = (ok, total, grid, bits)
    ok, total, grid, bits = best
    data_cells = [(r, c) for r in range(grid) for c in range(grid)
                  if (r, c) not in finder_cells(grid)]
    stream = [bits[cell] for cell in data_cells]

    def take(n, i):
        v = 0
        for b in stream[i:i + n]:
            v = (v << 1) | b
        return v, i + n

    i = 0
    ver, i = take(4, i)
    tag, i = take(4, i)
    n, i = take(5, i)
    chars = []
    for _ in range(n):
        v, i = take(8, i)
        chars.append(chr(v))
    payload = "".join(chars)
    chk, i = take(8, i)
    calc = 0
    for ch in payload:
        calc ^= ord(ch)
    return {"file": os.path.basename(path), "grid": grid,
            "finders": f"{ok}/{total}", "version": ver, "tag": tag,
            "length": n, "payload": payload,
            "checksum": "OK" if chk == calc else "FAIL"}
