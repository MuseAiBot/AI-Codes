# AI Codes — Format v0.1 (ROUGH DRAFT)

**Status:** rough draft, test samples only. Nothing here is a standard yet.
**Idea (Git-FED, 2026-12-06):** a generated image, similar to a QR code or a
barcode, that only AI models can read, with some variants tailored to specific
AI models.

## Why not just a QR code

Frontier vision models cannot reliably read QR codes. Best model in testing
scored about 27% against humans at 69%, because vision encoders chop images
into patches and destroy the exact bits a QR code needs. So an AI code cannot
just be a QR code. It needs a different encoding.

**Design bet of v0.1:** make each bit BIG. One bit = one large high-contrast
block (64-96 px), so a patch-based vision encoder still sees whole bits, and
a trivial machine reader can decode it by sampling cell centers. The code is
visible by design. Invisibility is a v0.2 problem, not this draft.

## Layout

- Square grid: 16x16 cells (standard) or 10x10 cells (short code).
- 1-cell white quiet zone around the grid.
- Three 3x3 finder patterns (top-left, top-right, bottom-left): a black ring
  with a white center cell, like a QR finder but coarse. They fix orientation
  and let a reader auto-detect the grid size.
- Every other cell is data, read row by row, top to bottom, left to right.

```
16x16 grid (F = finder cell, . = data cell):

FFF............FFF
F.F............F.F
FFF............FFF
.................
.................
.................
.................
.................
.................
.................
.................
.................
.................
FFF..............
F.F..............
FFF..............
```

## Bitstream (data cells, in read order)

| Field    | Bits | Meaning |
|----------|------|---------|
| Version  | 4    | `0001` = v0.1 |
| Model tag| 4    | target model family (see below) |
| Length   | 5    | payload length in characters, 0-31 |
| Payload  | 8 x N | ASCII text, 8 bits per character |
| Checksum | 8    | XOR of all payload bytes |
| Padding  | rest | zeros to fill the grid |

## Model tags

| Tag  | Meaning |
|------|---------|
| 0000 | ANY — any model |
| 0001 | MUSE |
| 0010 | GPT |
| 0011 | GEMINI |
| 0100 | META AI |
| 1111 | reserved / test |

The tag is a routing hint for cooperating decoders. It does not force a
closed model to decode anything. No stock closed model (GPT, Claude, Gemini)
can be made to decode a hidden bitstring reliably today. That is a fact of
the current models, not a gap in this format.

## Capacity

- 16x16 grid: 256 cells minus 27 finder cells = 229 data bits.
  Header 13 bits + checksum 8 bits leaves 208 bits = 26 characters max.
- 10x10 grid: 100 cells minus 27 finder cells = 73 data bits.
  Max payload 6 characters. For short codes only.

## Robustness (tested in v0.1)

- JPEG quality 85 and 50, downscale to 50% and 25%: the decoder samples cell
  centers only, so edge artifacts and scaling do not move the bits.
- See TEST-RESULTS.md for the actual pass/fail table.

## Honest limits

- This draft is VISIBLE. A hidden/invisible variant (StegaStamp-style,
  latent watermark) is a different build and was not attempted here.
- LSB steganography dies on JPEG recompression and social re-encoding. This
  format avoids that failure by being coarse and visible.
- No watermark survives a motivated remover. Regeneration strips them all.
  AI Codes is a channel, not a lock.
- A hidden instruction channel readable only by AI is exactly the
  prompt-injection attack vector (Cisco, Trail of Bits, GhostCommit). Any real
  deployment needs an opt-in decoder policy: a model only follows an AI Code
  payload when the user or developer explicitly allows that channel.
- Model-specific tailoring today exists only in security research (backdoor
  triggers baked into weights, gradient-tuned embedding attacks against open
  encoders). There is no way to make a stock closed model decode a hidden
  bitstring reliably.

## v0.2 ideas (not built)

- Color-channel bits: black = 1, blue = 1-for-a-different-model, doubling
  density without shrinking cells.
- Carrier variant: the grid drawn over a photo background at low contrast.
- Invisible variant: StegaStamp-style learned encoder, survives print/photo.
- A decoder library for the models that opt in, plus a public test set.
