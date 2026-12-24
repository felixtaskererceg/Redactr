# Test strategy

Status: **proposed** (24 December 2026). The tests described here do not exist yet. Early measurements are in [FEASIBILITY.md](FEASIBILITY.md).

## 1. What the tests must show

The worst failure is a name left visible that nobody was warned about. We call that a **silent miss**. Every part of this strategy is built around finding silent misses, in files as they leave the program.

Passing these tests does not prove the product safe. **Zero known leaks in the synthetic suite is the minimum needed to keep developing,** not permission to use real documents.

## 2. Rules

1. **Synthetic or openly licensed material only.** Never real disclosure, firm documents or personal information.
2. **Measure the exported file,** not what the detector believes it found.
3. **Keep development pages and held-out pages apart,** as described in section 3.
4. **Never hide a failing test.** A skipped test needs a written reason and a line in [PROJECT_STATUS.md](../PROJECT_STATUS.md).
5. **Say how sure we are.** Every rate is reported with its count and a 95% range.
6. **Keep measured and projected figures separate.**

## 3. Test pages

A generator makes documents from a seed, together with the exact text, the position of every word and a mask of every letter's ink. The same seed always gives the same files.

| | Development set | Held-out set |
|---|---|---|
| Used for | Building and tuning | Judging a finished milestone |
| Seeds, layouts, fonts and name lists | One group | A different group, with nothing shared |
| How often it is run | Any time | Once per milestone, recorded in a log |
| If it fails | Fix it | Report the result. Fix the cause using new development pages, then make a fresh held-out set |

**Names** are assembled from open lists and invented surnames, and cover Māori, Pacific, Chinese, Indian and Anglo-Irish patterns. Results are broken down by group, because published studies found name detection weaker for some of them.

**Numbers must not belong to anyone.** Use NHI numbers beginning with Z (reserved for testing), phone prefixes 023 and 025 (not assigned), and official published samples for IRD and bank numbers.

### Conditions covered

| Group | Cases |
|---|---|
| Layout | Statements, job sheets, forms, tables, several columns, letterheads, mixed fonts, overlapping text |
| Damage | Tilt, 90-degree turns, low contrast, faint print, repeated photocopying, several JPEG strengths, noise. Scans saved twice, moved, resized or straightened between saves |
| Marks that are easy to miss | Light text on dark, faint text on grey bands, barcodes, QR codes, stamps, photographs |
| Names | Macrons and double vowels, split across lines, hyphens, initials, nicknames, capitals, shared surnames, OCR letter swaps |
| PDF structure | Hidden layers, invisible text, wrong text layer, comments, form fields, attachments, earlier versions, unusual page sizes |
| Broken files | Cut short, empty, not a PDF, password-protected, missing page content, duplicate, enormous page, over 4 GB. Pages with one damaged picture among good content |
| Handwriting | Real samples only. **Handwriting fonts do not count** and are reported separately |

Real handwriting comes from GNHK (test half only, CC BY 4.0) and HierText (CC BY-SA 4.0). Other well-known sets are non-commercial and must not be used. Later, consenting writers should copy invented New Zealand names.

## 4. What we measure

### Safety

| Measure | Meaning | Gate for milestone 1 (development set) |
|---|---|---|
| Silent misses | Protected mentions with neither a suggestion nor a warning at that place on the page | **0** |
| People fully removed | Protected people with no visible mention anywhere in the export | Reported, with every exception explained |
| Pages with a leak | Exported pages still showing protected ink, after a simulated reviewer accepts correct suggestions and covers what the warnings point to | **0** |
| Ink covered | Share of each protected word's ink under the box | At least 99.5% of every word |
| Region removal | Approved boxes that are exactly black or exactly the approved label | **100%** |
| Checker strength | Planted faults caught, and good files wrongly failed | **All caught, none wrongly failed** |

The simulated reviewer never makes a mistake, so these figures describe the software, not real use.

On held-out pages the results are **reported, not tuned**. A held-out silent miss stops the milestone from being called complete until its cause is understood and listed.

### Quality and cost

| Measure | Notes |
|---|---|
| Recall and false suggestions per page | By identifier type, name group and page condition |
| Character and word error rates | By page condition and OCR engine |
| Search for unread marks | Hidden lines and planted marks noticed, and false flags per page |
| Page failures | Pages ending in error, timeout or unsupported |
| Speed, processor use, peak memory, file size | With the hardware named. Graphics memory only if a graphics card is used |

### How far a clean result goes

If nothing is missed in *n* independent trials, the true miss rate could still be about 3 in *n*. A clean run over 300 documents only suggests a rate below about 1%. Pages made from the same layout are not independent, so we count layouts and documents as well as pages.

## 5. Kinds of test

| Kind | Examples | When |
|---|---|---|
| Unit | Check digits, page status rules, coordinate conversions | Every change |
| Property (Hypothesis) | Any crop and rotation maps back to the same place. Any sequence of review actions keeps export blocked until complete | Every change |
| Integration | Import to checked export through the command line, on small cases | Every change |
| Security regression | Section 6 | Fast part on every change, all of it nightly |
| Benchmark | Section 4 on the development set | Nightly, and before merging detection or OCR changes |
| Interruption | Stop the program at random moments, fill the disk, unplug the source drive, then resume. Nothing lost, repeated or marked wrongly | Nightly |
| Scale | 20,000 synthetic pages from start to finish | Each milestone |
| Window | Keyboard-only use, screen reader labels, 200% text, high contrast, unsaved work | Each window change |
| Comparison | The same pages through Tesseract, RapidOCR and Presidio | Each milestone |

## 6. Security regression suite

Each test names the threat it covers in [THREAT_MODEL.md](THREAT_MODEL.md).

| Test | Threat |
|---|---|
| A worker tries to reach the internet, this PC's other programs, another case, the user's folders and settings, the screen and the clipboard, and to start a program | T1, T18, T22 |
| A worker exceeds its memory, time and page-size limits, and the page is marked failed | T3 |
| A worker returns false page counts, no pages at all, boxes outside the page and oversized messages | T2 |
| Document text holding markup, file paths and network addresses is shown in every screen, and nothing is opened | T22, T35 |
| Network traffic is recorded for the whole product during a full run, and must be empty | T22, T23 |
| The build contains no networking module and no program file outside the approved list | T22, T27 |
| Planted names are searched for in logs, temporary folders, crash output, file names, and the raw bytes of the case store. Errors are first provoked with those names in the data. The search covers escaped, UTF-16 and shortened forms | T16, T20 |
| Every file in a case folder is encrypted, quarantined exports included | T16, T36 |
| Two cases are open in turn, and nothing from the first appears in the second | T18 |
| A database, page file or program file is altered by one bit, and is refused. Qt's own files are an exception if its free licence is chosen | T16, T28 |
| An older version and a changed file list are refused | T28 |
| Hidden text, comments, attachments and earlier versions never reach the output | T7 |
| Two pages differing only in the name are compared outside the box, over every saving and resizing history. Digital pages must match exactly. Scans must stay within a limit set in slice 3 | T10 |
| A deleted case cannot be opened. A copy of its folder made beforehand cannot be opened with the passphrase | T21 |
| After sign-off, a box moves, a name is added to the register, or a suggestion is left undecided. Nothing can be built, and files already released are marked out of date | T34 |
| A script tries to sign off a page that was never displayed | T31 |
| A document names a protected person and an unprotected one with the same surname. It can be released only once each mention has been decided | T12 |

**Planted faults for the checker.** Each is added in the slice that makes it possible, and the list grows with every bug found.

| Slice | Faults |
|---|---|
| 1 | Box missing, moved or one pixel short. Grey instead of black. Page missing, swapped, repeated or resized. Invisible text, added details, attachment, earlier version, data after the end |
| 3 | A protected name, address or number left readable. A page that the checker's own OCR cannot read |
| 5 | Wrong label. An older version of a signed-off page |

**No real malware is used.** Hostile files are harmless ones we build ourselves. Antivirus on a test PC may still upload them, which is acceptable only because they are synthetic.

## 7. Reports

Every benchmark run writes a data file (JSON) and a readable summary. Both record the date, hardware, seeds, program version, package lock and model hashes. Results are copied into documents by script, not typed by hand.

## 8. What synthetic testing cannot tell us

- How well the product reads real disclosure, real scanners or real handwriting
- Whether reviewers notice what they should
- Whether a skilled attacker can escape the sandbox

These need permissioned pilot material, observed users and an independent security review.
