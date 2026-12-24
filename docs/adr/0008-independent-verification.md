# 0008. Check exports with separate code, and quarantine failures

Status: proposed, 24 December 2026

## Context

The code that makes a file is the wrong code to judge it. At least one competing product does not check its image-only output, and another tells users to inspect scans by eye.

A checker can also pass a bad file by accident. If its OCR reads nothing, it finds no names. If it trusts the exporter's list of boxes, it cannot notice a box that was lost from that list.

## Decision

- Write every export to quarantine inside the case store first, encrypted like everything else there.
- Read the built file back in a fresh sandboxed program that shares no export code. The engine decrypts the file for it as it reads.
- Release the file only if all eight checks pass:

| No. | Check | Fault it is meant to catch |
|---|---|---|
| 1 | Only the expected PDF objects, one revision, nothing before or after | Hidden content |
| 2 | Page count, order and sizes | Lost, repeated or swapped pages |
| 3 | Every approved redaction is exactly black or holds exactly its approved label. The places come from the recorded decisions, not from the exporter's boxes | A lost, moved or short box |
| 4 | Each page matches the one signed off. Outside the boxes and their cleaned surroundings, it matches the stored picture | An out-of-date page, or a page that changed after review |
| 5 | No text can be extracted | An invisible text layer |
| 6 | Fresh OCR finds no protected name, address or number | A mention that was covered elsewhere and missed here |
| 7 | That OCR finds again the text that was read outside the boxes | A checker that reads nothing |
| 8 | No new unexplained marks | Text or codes that appeared or were never noticed |

- **In check 6, judge each hit by its place on the page.** It is allowed only where a reviewer decided, at that spot, to leave that person visible. Without this rule, a document that mentions an unprotected person with the same surname could never be released.
- Use a different detector and a different recogniser for that OCR than for the first reading.
- A pass belongs to one file, identified by its hash. The released copy is hashed again.
- The program offers no override. Failed files stay in quarantine, visible only inside the program.

## Why

- In testing, the structure check caught four planted faults with no false alarms.
- **The second reader is a weak check, and must not be relied on alone.** On photocopied pages the first reader missed 3 of 82 mentions. Four of the five second readers tried missed the same three, and the fifth found one of them.

## Consequences

- Export takes about as long again as reading, because each page is read twice. The cost will be measured.
- A pass means that the approved boxes are gone and that no protected name was found again, other than where someone chose to leave it. It does not mean everything that should have been covered was covered. The report states this.
- The checker is tested by planting faults. A checker that has never failed a bad file proves nothing.
- On JPEG pages a label is compared after the same compression, because JPEG changes the edges of letters.
- How much text check 7 must find again, and how much JPEG difference check 4 allows, are set from development pages in slices 1 and 3.

## Revisit if

An external tool offers an independent check with a usable licence.
