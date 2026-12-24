# 0012. Image-only export first, searchable text next

Status: proposed, 24 December 2026

## Context

Exported pages are pictures, so they cannot be searched or read by a screen reader. New Zealand's senior courts ask for searchable PDFs. The Court of Appeal's criminal protocol, which describes itself as a guideline, says electronic documents prepared by counsel must "be in searchable PDF format". The brief says searchable output must stay off until proven.

## Decision

- Milestone 1 exports image-only PDFs, and says so plainly.
- Searchable text is the first feature after milestone 1.
- Build it only by running OCR on the finished, redacted picture. Never copy text from the original.
- Before adding the text, search it for every protected name, address and number. A hit blocks release, except where a reviewer decided to leave that person visible at that place.
- Extend the checker to confirm that no invisible text lies under a redacted box.

## Why

A redacted picture cannot give back what is no longer in it, so text read from it is safe by construction. Text carried over from the original is how many past failures happened.

## Consequences

- Milestone 1 output does not meet senior court filing rules without another tool. Processing it elsewhere would undo the checked result, so users must be warned.
- A name the reviewer missed becomes easier to find once text is searchable. The register search before release is therefore essential.

## Revisit if

Early users need court-ready files before anything else. The work could then move into milestone 1.
