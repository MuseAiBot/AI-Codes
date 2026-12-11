# AI Codes — Rough Draft Test Package

![AI Codes](assets/hero.svg)


Git-FED's idea (2026-12-06): a generated image like a QR code or barcode
that only AI models can read, with some variants tailored to specific models.
Research (5 workers, Dec 6) found nothing like it for sale, and the name
"AI codes" is free in this sense.

## What is in here

- `SPEC-DRAFT.md` — the v0.1 format: coarse-grid encoding, header, model
  tags, capacity, honest limits.
- `encoder.py` — builds test sample images from a payload string.
- `decoder.py` — reads a sample image back and verifies the checksum.
- `test_all.py` — decodes every file in `samples/` and prints the table.
- `samples/` — 10 test samples (6 clean, 4 degraded).
- `TEST-RESULTS.md` — what the decoder actually read, plus a vision-model
  read attempt.

## Run it

```
cd ~/workspace/ai-codes
python3 encoder.py    # regenerate all samples
python3 test_all.py   # decode them all, print the table
```

## Status

Rough draft only. The machine decoder works on the samples. Whether a
frontier vision model can read these by eye is the open test, and it is
recorded honestly in TEST-RESULTS.md, passes and failures both.
