# Project status

Updated 24 December 2026.

> This product is not authorised for real confidential legal documents until independent security evaluation and the necessary legal and operational approvals are complete.

## In one paragraph

Research, trials and design are finished. **No product code exists.** The plan is waiting for the owner's approval, and building starts with slice 0 of the [roadmap](docs/ROADMAP.md) once it is given.

## Completed functionality

| Item | State |
|---|---|
| Product features | None |
| Research and trials | Done. Results in [FEASIBILITY.md](docs/FEASIBILITY.md), throwaway scripts in [research/spikes](research/spikes/README.md) |
| Design documents | Written, not approved |
| Design review | Two reviews on 24 December 2026, one of security and one against the brief. Both were done by separate AI agents, not outside experts. Their findings led to the changes listed below |

## Current tasks

None in progress. Waiting for decisions.

**Needed before building starts**

1. Approve the plan, or change it.
2. Choose how strict sign-off is: every page (recommended), or flagged pages plus a sample ([ADR 0007](docs/adr/0007-review-gate.md)).
3. Say where the project should live. It is now in a synced work folder.
4. Confirm who owns this work, given study and employment commitments ([ROADMAP.md](docs/ROADMAP.md), section 7).

**Needed later**

5. Whether searchable output should move into milestone 1: before slice 5. Senior courts ask for it ([ADR 0012](docs/adr/0012-searchable-output-later.md)).
6. The Qt licence, or WPF instead: before window work ([DEPENDENCY_LICENSES.md](docs/DEPENDENCY_LICENSES.md)).
7. First customers, product name and company registration: before release, but best started now.

## Outstanding defects

The product has none, because it does not exist. The trials exposed these faults in tools we plan to use, and the design has to handle each one:

| Found | How the design handles it |
|---|---|
| An OCR model returned nothing, and no error, for a readable page | Search for marks nobody read |
| The first version of that search passed barcodes, photographs and most light or faint text on shaded bands | Two further checks. Both worked in trials, with some false flags on faint pages |
| A second OCR reader missed the same text as the first | The checker is not relied on to find missed names. A person signs off every page |
| PDFium draws blank pages and half-missing pictures without an error | Warnings for blank pages, and each picture tested by itself |
| Text stored in a PDF can differ from what is visible, in both directions | OCR on every page, and a comparison |
| RapidOCR drops lines that come back blank | Our own runner |
| Traces of a name reach up to 41 pixels from its box on scans saved more than once | The area around a box is reduced to plain paper and plain ink |
| Ordinary (4:2:0) colour JPEG never gives exact black | Not used for output |
| The Windows sandbox alone let a worker copy the screen and read the list of recent files | A hidden desktop and a restricted identity for each worker |
| Qt opens files named inside document text | All document text is shown as plain text |
| Ordinary Python errors repeat the data that caused them | Logs hold our own codes, never an error's text |
| `PySide6-Essentials` includes 24 GPL-only files | Approved list of files in the build |

## Architectural decisions

Thirteen, all proposed: see [docs/adr](docs/adr/README.md).

**Changed after review:** the sandbox (0003), what surrounds a box (0006), what a sign-off covers and what blocks export (0007), what the checker looks for (0008), and how deleted cases stay closed (0009).

## Test results

No automated tests exist. The trial results are development figures from small sets of synthetic pages, and say nothing reliable about real documents. They are in [FEASIBILITY.md](docs/FEASIBILITY.md).

## Unresolved security concerns

Most important first:

1. **The project sits in a synced work folder.** Code and test files are copied to someone else's cloud account. Move it before building.
2. **Nothing has been reviewed by an independent security expert.**
3. **Text can still be missed.** On photocopies the best method left about 8% of name words not fully covered. Sign-off by a person is the main defence.
4. **Real scans are untested,** including how far traces of a name spread beside a box.
5. **Box width can hint at a name.** Covering the whole line is the only full answer.
6. **Handwriting has no detector of its own.** It depends on reading badly, or on a person noticing it.
7. **A hijacked PDF reader could still lie about its own document,** and the picture it makes is what gets exported.
8. **The sandbox has been tried on one PC only.** Office security software may interfere. This is the first test of slice 1.
9. **PDFium fixes can arrive late.** In late 2026 its Python package brought in a new version only every 33 to 52 days. A faster route is planned but not built.
10. **Antivirus may upload suspicious files** for analysis. Each firm must set its own policy.

## Recommended next steps

1. Decide the first four items above.
2. Build slice 0, then slice 1, starting with the sandbox on a second PC.
3. Meanwhile, interview firms and agencies. Demand from defence firms is not yet proven ([COMPETITOR_RESEARCH.md](docs/COMPETITOR_RESEARCH.md)).
