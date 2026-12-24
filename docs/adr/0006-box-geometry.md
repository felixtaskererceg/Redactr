# 0006. Cover the letters, then clean away their traces

Status: proposed, 24 December 2026

## Context

A box can be solid black and still leak in two ways.

- **Traces beside the box.** JPEG works in squares of 8 by 8 pixels and spreads each letter's effect across them. Ordinary colour JPEG stores colour at half detail, so each colour square covers 16 by 16. A tight box leaves faint marks outside it, and in testing these told two names apart every time.
- **Width.** The gap a name leaves hints at its length. Published work sorted 235,560 names into about 250 distinct widths at 300 dpi. For someone who already has a short list of names, that can be enough.

An earlier draft of this record grew each box to whole JPEG squares plus two pixels. That works for a scan saved once. Real files are often saved, moved and resized several times. Traces of coloured ink then reached 41 pixels, further than any box that spares the neighbouring lines.

## Decision

1. Cover the full height of the letters, taking the larger of the tight and loose character boxes, and add padding.
2. Round the box out to the 8-pixel grid of the stored page picture, so that JPEG pages hold exact black.
3. Where the area came from a scan or an embedded picture, clean its surroundings. Within 6 mm of the box, every pixel becomes plain paper or plain ink. The paper colour is measured from beyond that distance, so that it cannot depend on the hidden name.
4. On a photograph, where cleaning would spoil the picture, grow the box by 6 mm instead.
5. Do this before the reviewer sees the page, so that people approve exactly what will be exported.
6. Store the final boxes once and reuse them for every export. New padding each time would leak more.
7. Let a person be set to "cover to the end of the line" or "cover the whole line", and recommend it where width could identify them.
8. Warn when a box covers part of a neighbouring line.

## Why

Seven histories of saving, moving and resizing were tried, in black and in blue ink, on white and on grainy paper. Pages identical except for a same-width name were compared, 1,680 times in all, just outside a box with two pixels of margin:

| Treatment | Pairs that still differed | Furthest | Most pixels |
|---|---|---|---|
| None, in 16 greys | 1,631 | 41 pixels | 416 |
| Light pixels turned to paper | 242 | 28 pixels | 15 |
| **Plain paper or plain ink (chosen)** | **74** | 27 pixels | **3** |

All 74 were blue ink on scans saved more than once.

## Rejected

- **A wider box.** It would need 5 mm on every side, which covers the lines above and below.
- **Random padding.** A 2026 preprint found that repeated releases leak more.
- **Shifting the following text to hide the gap.** Effective, but it changes how evidence looks.
- **Blurring or pixelating.** Both can be reversed.

## Consequences

- Text close to a box looks harsher than the rest of the page. The report says why.
- Very faint marks within 6 mm of a box may disappear. The reviewer sees the result before signing it off.
- Unless the whole line is covered, some width information remains. The report and the threat model say so.

## Revisit if

Tests on real scanner output show traces that survive this.
