# 0007. Every page needs a person's sign-off

Status: proposed, 24 December 2026. **The default strictness is the owner's decision.**

## Context

Export must be blocked while required review is incomplete, so "required" needs a definition. Automatic detection will miss things. A page with no suggestions may be clean, or may be a page where detection failed.

## Decision

**Who and what**

- By default, a named person must sign off every page before its document can be exported.
- Pages with suggestions or warnings must be opened one at a time.
- Pages with neither may be signed off from a grid of readable thumbnails. The report records which way each page was signed off.
- Every warning needs its own answer.
- Each redaction can carry a reason code.

**What a sign-off covers**

- It covers one exact finished page: the picture with its boxes filled, labels drawn and surroundings cleaned. Those bytes are stored and exported unchanged.
- It also records the decisions, the version of the register used to search the page, and the program version.
- Changing a decision or a label on a page reopens it. Changing the register starts a new search of the case, and reopens every page where that search finds something new.
- If a page reopens after its file was released, that file is marked out of date.
- Decisions are added to a history and never overwritten.

**What blocks export.** A document cannot be built while any page:

1. is not signed off or withheld,
2. has a suggestion nobody has decided on,
3. has an unanswered warning, including one from the consistency check, or
4. has not been searched with the current register.

**No sign-off without looking**

- The engine gives the window a one-time code each time it displays a page, and accepts a sign-off or a warning's answer only with that code.
- The command line cannot sign off pages. The one exception is a case marked as a synthetic test when it is created. That mark cannot be removed, and every page exported from the case is stamped "TEST".

## Why

- In *R v Johnson* [2023] NZHC 2948, a rushed batch left a protected witness's name on one document, and a detail removed from a statement stayed visible in an officer's notes. Both are failures of review, not of file handling.
- Storing the finished page means that nothing is redrawn after review. An update to the PDF library cannot quietly change an approved page.

## Alternative for the owner to consider

Require sign-off only for pages with suggestions or warnings, plus a random sample of the rest. This is much faster. At five seconds a page, 20,000 pages take about 28 hours of reading. It also accepts that a page the software misjudged may never be seen. The report would have to say so.

## Consequences

- Large cases take real human time, and the product should make that time efficient rather than hide it.
- The one-time code proves that a page was displayed, not that anyone read it.
- Until the window exists, the whole journey can be tried only on synthetic test cases.
- Finished pages take extra disk space, about as much again as the stored pictures.

## Revisit if

Pilot users show that full sign-off leads to careless clicking.
