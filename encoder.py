#!/usr/bin/env python3
"""AI Codes v0.1 - coarse-grid encoder (ROUGH DRAFT).

Design: unlike a QR code, whose tiny modules get destroyed by the patch-based
vision encoders in frontier models, an AI Code uses LARGE high-contrast cells
(one bit per big block) so a vision model or a simple machine reader can see
each bit. See SPEC-DRAFT.md for the full format.
"""
from PIL import Image, ImageDraw
import os

MODEL_TAGS = {"ANY": 0b0000, "MUSE": 0b0001, "GPT": 0b0010,
              "GEMINI": 0b0011, "META": 0b0100}
TAG_NAMES = {v: k for k, v in MODEL_TAGS.items()}


def bits_of(text):
    bits = []
    for ch in text:
        v = ord(ch)
        for i in range(7, -1, -1):
            bits.append((v >> i) & 1)
    return bits


def build_bits(payload, tag):
    ver = [0, 0, 0, 1]                                   # version 1
    tagbits = [(tag >> i) & 1 for i in range(3, -1, -1)]  # 4-bit model tag
    n = len(payload)
    lenbits = [(n >> i) & 1 for i in range(4, -1, -1)]    # 5-bit char count
    pbits = bits_of(payload)                              # 8 bits per char
    chk = 0
    for ch in payload:
        chk ^= ord(ch)
    chkbits = [(chk >> i) & 1 for i in range(7, -1, -1)]  # 8-bit XOR checksum
    return ver + tagbits + lenbits + pbits + chkbits


def finder_cells(grid):
    cells = set()
    for (r0, c0) in [(0, 0), (0, grid - 3), (grid - 3, 0)]:
        for r in range(r0, r0 + 3):
            for c in range(c0, c0 + 3):
                cells.add((r, c))
    return cells


def finder_bit(r, c, grid):
    # 3x3 donut: black ring, white center
    for (r0, c0) in [(0, 0), (0, grid - 3), (grid - 3, 0)]:
        if r0 <= r < r0 + 3 and c0 <= c < c0 + 3:
            return 0 if (r == r0 + 1 and c == c0 + 1) else 1
    return None


def encode(payload, tag, grid=16, cell=64, out=None):
    bits = build_bits(payload, tag)
    finders = finder_cells(grid)
    data_cells = [(r, c) for r in range(grid) for c in range(grid)
                  if (r, c) not in finders]
    if len(bits) > len(data_cells):
        raise ValueError(f"payload too long: {len(bits)} bits > "
                         f"{len(data_cells)} cells")
    size = grid * cell + 2 * cell  # 1-cell white quiet zone
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img)

    def paint(r, c, bit):
        x0 = cell + c * cell
        y0 = cell + r * cell
        col = (0, 0, 0) if bit else (255, 255, 255)
        draw.rectangle([x0, y0, x0 + cell - 1, y0 + cell - 1], fill=col)

    for (r, c) in finders:
        paint(r, c, finder_bit(r, c, grid))
    for i, (r, c) in enumerate(data_cells):
        paint(r, c, bits[i] if i < len(bits) else 0)
    img.save(out)
    return out


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "samples")
    os.makedirs(out, exist_ok=True)
    jobs = [
        ("sample-01-hello.png", "HELLO AI", MODEL_TAGS["ANY"], 16, 64),
        ("sample-02-url.png", "fedpromptly.com", MODEL_TAGS["ANY"], 16, 64),
        ("sample-03-muse.png", "MUSE-1", MODEL_TAGS["MUSE"], 16, 64),
        ("sample-04-gpt.png", "GPT-4", MODEL_TAGS["GPT"], 16, 64),
        ("sample-05-long.png", "AI-CODES-V01-TEST", MODEL_TAGS["ANY"], 16, 64),
        ("sample-06-short.png", "FED1", MODEL_TAGS["ANY"], 10, 96),
    ]
    for name, payload, tag, grid, cell in jobs:
        encode(payload, tag, grid, cell, os.path.join(out, name))
        print("wrote", name, "payload=", payload)
    base = Image.open(os.path.join(out, "sample-01-hello.png"))
    base.save(os.path.join(out, "sample-01-jpeg85.jpg"), quality=85)
    base.save(os.path.join(out, "sample-01-jpeg50.jpg"), quality=50)
    base.resize((576, 576), Image.LANCZOS).save(
        os.path.join(out, "sample-01-half.png"))
    base.resize((288, 288), Image.LANCZOS).save(
        os.path.join(out, "sample-01-quarter.png"))
    print("wrote degraded variants")
