# 0005. Search for registered people first; name models only assist

Status: proposed, 24 December 2026

## Context

In criminal disclosure the reviewer usually knows whom to protect. Automatic name detection is weaker than it looks: the best model tested labelled 82% of name words on perfect text and 71% on photocopies. Published studies also report lower accuracy on Indigenous and Asian and Pacific names.

## Decision

- The main detector is a per-case register of people, holding every name, spelling, alias and identifier.
- Search for it several ways: exact, normalised, tolerant of misspelling, and by context for initials and short names.
- Add patterns for New Zealand identifiers, using only published rules.
- Add a name model that suggests people the reviewer has not listed. Label it clearly as assistance, and run it in the sandbox, because it reads text from hostile documents.
- Combine results from all methods. No method can cancel another.
- Do not depend on Presidio. Compare against it in tests.

## Why

- Matching on name parts with limited tolerance fully covered 99% of name words on ordinary scans, 98% on faint scans and 92% on photocopies. Exact full names managed 43%, 43% and 31%. Titles and single-letter initials were left out of these figures.
- Presidio has no New Zealand patterns, and it discards results that fail a check digit. In testing, one misread digit made 98.7% of genuine IRD numbers fail.

## Rejected

- **A language model as the detector.** Too slow on an ordinary PC, sometimes returns unusable output, and could be steered by text in a document.
- **Percentage confidence.** The scores are not probabilities, and would invite false trust.

## Consequences

- The quality of the register decides the quality of the result, so the product must help build it: suggest variants, and list names that are not yet registered.
- Shared surnames cause extra suggestions. This costs review time, which is the right way to fail.

## Revisit if

An independent test shows a local name model with much better recall on New Zealand names and poor scans.
