# 0004. Read with PP-OCRv6, then look for what it missed

Status: proposed, 24 December 2026

## Context

Text that OCR never notices is the most dangerous kind of miss, because nothing reports it. In testing, one good engine returned no text and no error for a whole readable page. OCR confidence cannot reveal this, since a score exists only for text that was found.

## Decision

1. Run OCR on every page, including pages that already have digital text.
2. Use PP-OCRv6 models through ONNX Runtime: tiny detector, small recogniser.
3. After reading, look for marks that no text box covers and warn about them. One check finds text-sized marks, lighter or darker than what surrounds them. Another finds large marks: barcodes, QR codes, stamps and photographs.
4. Retry only doubtful regions, using other detectors, the medium recogniser, higher resolution and contrast repair.
5. Keep and search every reading of a region, not only the best.
6. Send whatever is still doubtful to a person. Handwriting has no detector of its own, so it is caught only when it reads badly or not at all.
7. Keep OCR behind an interface so that engines can be swapped and compared.

Ship a small OCR runner of our own on top of ONNX Runtime. Keep the RapidOCR package for development and tests only, as the reference our runner is compared with.

## Why

- The chosen pair had the best recall on damaged pages of the readers tested, and was faster than the next size up.
- PP-OCRv6 can write all ten macron vowels. Its models are Apache-2.0.
- RapidOCR adds 13 packages, including a web client and an LGPL library, and silently drops lines that come back blank. Of 15 planned packages it was the only one that failed with Python's networking modules removed.
- The first unread-ink check flagged 22 of 24 protected words on the page the engine skipped. It missed every barcode, QR code and photograph, and most light or faint text on shaded bands. The two checks in point 3 found all of those that were still on the page.

## Rejected

- **The PaddleOCR package.** PaddlePaddle has no Python 3.14 build. The package brings in model-download services, and by default returns positions that do not match the original page.
- **Tesseract as the main engine.** Weaker on damaged pages. Kept as a comparison and possible second opinion.
- **Windows built-in OCR.** No confidence scores, no macrons, and nothing found on turned pages.
- **Surya, Chandra and similar.** Their model licences bar larger firms and competing products.

## Consequences

- OCR on every page costs time: about 10 hours for 20,000 pages on the test laptop, projected.
- We own more code: finding text regions, decoding characters and mapping boxes back to the page. It has not been written yet.
- Handwriting is routed to people. No local model we found reads handwritten names reliably, and the best published error rate on real name fields is 23 to 30% of characters.

## Revisit if

Held-out results favour another pairing, or skipping OCR on trusted digital pages is shown to be safe.
