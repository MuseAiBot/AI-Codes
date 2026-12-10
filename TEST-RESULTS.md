# AI Codes v0.1 — Test Results (2026-12-06)

## Machine decoder (decoder.py + test_all.py)

10 of 10 samples decoded correctly. Every finder check 27/27, every
checksum OK.

| Sample | Grid | Tag | Payload | Checksum |
|--------|------|-----|---------|----------|
| sample-01-hello.png | 16 | ANY | HELLO AI | OK |
| sample-01-half.png (50% scale) | 16 | ANY | HELLO AI | OK |
| sample-01-quarter.png (25% scale) | 16 | ANY | HELLO AI | OK |
| sample-01-jpeg85.jpg | 16 | ANY | HELLO AI | OK |
| sample-01-jpeg50.jpg | 16 | ANY | HELLO AI | OK |
| sample-02-url.png | 16 | ANY | fedpromptly.com | OK |
| sample-03-muse.png | 16 | MUSE | MUSE-1 | OK |
| sample-04-gpt.png | 16 | GPT | GPT-4 | OK |
| sample-05-long.png | 16 | ANY | AI-CODES-V01-TEST | OK |
| sample-06-short.png | 10 | ANY | FED1 | OK |

What this proves: the coarse-grid format survives JPEG compression down to
quality 50 and downscaling to 25%, and both grid sizes and both model tags
round-trip. The decoder samples cell centers, so edge artifacts do not move
the bits.

## Vision-model read test (Muse reading the images by eye)

- **Short code (10x10, FED1):** header read correctly by eye — version 1,
  tag ANY, length 4. The three finders and the grid structure are clear.
  Full 53-bit payload extraction by eye was NOT reliable: in the middle rows
  adjacent black cells merge visually and single-cell columns get lost.
- **Standard code (16x16, HELLO AI):** the first two rows read correctly by
  eye with effort (header + start of payload matched the decoder). The full
  85-bit payload is not reliably readable by eye.

What this proves: a vision model can see the structure and read a short
header, but pure by-eye reading of a full payload is at the edge of what
works. That is a real finding, not a failure of the test. It points the
format at its next step: either even coarser cells for eye reading, short
codes only for eye reading (long codes go through a decoder tool), or a
reader that crops and zooms before reading.

## Open questions (not settled by this draft)

- Can GPT, Gemini, or other frontier models read these at all? Untested.
  Only Muse's own eye was tested here.
- Does a printed-then-photographed code survive? Untested. StegaStamp is
  the known reference for surviving print/photo, and it is a different build.
- Invisible variant? Not attempted in v0.1. This draft is visible by design.
