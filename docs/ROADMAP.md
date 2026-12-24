# Roadmap

Status: **proposed, awaiting approval** (24 December 2026). Sizes compare the slices with each other. They are not time estimates.

## 1. How the work is ordered

- **The engine comes first.** The whole job works from the command line, on synthetic test cases, before any window is built. Real cases will always need the window, because pages can be signed off only after they have been displayed.
- **Each slice runs from end to end** and leaves something that can be tried. No placeholder services.
- **The riskiest question in a slice is tested first,** so that a wrong assumption costs little.
- **A slice is finished** when its tests pass, its limits are written down, and [PROJECT_STATUS.md](../PROJECT_STATUS.md) is up to date.

## 2. Milestone 1

| Slice | Size | What will work at the end | Proof |
|---|---|---|---|
| **0. Foundations** | Small | Locked packages, one command that runs every check, and a generator for synthetic documents | A banned import, an unlisted package and a wrong hash each stop the build |
| **1. One document, end to end** | Medium | A digital PDF goes in, a named person is found, approved boxes are applied, and a checked image-only PDF comes out. The PDF is only ever opened in the sandbox | Every planted fault in structure, pages and boxes is caught. Every escape attempt is blocked |
| **2. Whole cases** | Medium | Encrypted cases, folder import, a status for every page, duplicates, an error list, warnings for blank pages and damaged pictures, pause, cancel, resume and delete | Stopped at random moments, nothing is lost or repeated. No planted name is readable on disk. An old copy of a deleted case will not open |
| **3. Scanned pages** | Large | Our own OCR runner in the sandbox, straightening, positions mapped back, the checks for unread marks, retries, warnings, cleaning around boxes, and the checker's own OCR | Results agree with RapidOCR. The page that an engine silently skipped in testing raises a warning, and so do barcodes and light text on dark. A name left readable is caught |
| **4. Finding people** | Large | The register, name variants, tolerant and contextual matching, New Zealand identifiers, user patterns, suggested document types, and protecting one person while leaving others visible | Results by name group and page condition. People who share a surname are never merged |
| **5. Review rules and safe export** | Medium | Page sign-off, answered warnings, reason codes, hand-drawn and withheld areas, pseudonym labels, the consistency check, batch export and both reports | No sequence of actions can release an incomplete or out-of-date document. A wrong label is caught |
| **Decision point** | | The page viewer built twice, in PySide6 and WPF, and tried with screen readers and keyboard only | The owner chooses the toolkit and, if Qt, its licence |
| **6. Window: review** | Large | Case list, import progress, page viewer, suggested and approved boxes, moving between suggestions, drawing, shortcuts and sign-off | The full review can be done by keyboard alone. Markup in document text does nothing |
| **7. Window: the rest** | Medium | Register editor, search across documents, filters, error queue, export and summary screens, clipboard and screen-capture protection | Accessibility checks pass |
| **8. Scale and hardening** | Large | Suggestions for unlisted names, start-up warnings, a 20,000-page run, a standalone unsigned build, and the full security suite | Network recording of the whole product is empty. Speed and memory are measured, not projected |
| **9. Handover** | Small | The ten items below | The held-out benchmark is run once and reported as it falls |

**First test of all** (slice 1): does the sandbox work on a second PC with ordinary office security software? It has been tried on one laptop only, and every later slice depends on it. The owner would need to provide the PC.

**What slice 9 hands over**, as the brief lists it:

1. A working local application and command line
2. Exact installation and run commands
3. A synthetic demonstration case
4. An architecture overview
5. Actual automated test results
6. Actual OCR benchmark results, where they could be run
7. A dependency and licence report
8. A security limitations report
9. A prioritised defect list
10. A recommended next milestone

Each feature is marked as fully implemented, partly implemented, mocked, untested or planned.

## 3. Acceptance criteria

| Criterion from the brief | Slice | How it is shown |
|---|---|---|
| Import a synthetic multi-document case | 2 | A folder mixing good, duplicate and broken files |
| Distinguish digital and scanned pages | 2, 3 | Compared with known labels |
| Extract text and coordinates | 1, 3 | Compared with known positions |
| Suggest document types | 4 | Compared with known types |
| Perform local OCR | 3 | Runs inside the sandbox, with no network |
| Detect known protected identities | 1, 4 | Recall on exported pages |
| Review proposed redactions | 5, 6 | First by command line on synthetic test cases, then in the window |
| Add manual redactions | 5, 6 | Loaded from a file, then drawn |
| Export newly generated redacted PDFs | 1, 5 | Structure check on every file |
| Verify that approved regions are removed | 1, 5 | Planted faults must fail |
| Detect intentionally unprocessed pages | 2, 5 | Pages are deliberately left out, and export must refuse |
| Preserve originals | 1, 2 | Hashes compared before and after |
| Resume interrupted processing | 2, 8 | Stopped at random moments, then again at full scale |
| Produce an audit report | 5 | Shareable report contains no planted name |
| No network access during processing | 1, 8 | Workers first, then the whole product |
| Export blocked while review or checks are incomplete | 5 | Property test over random action sequences |
| Tests pass and limitations are documented | 9 | Status file and handover documents |
| Zero known leaks in the synthetic suite | 5 onwards | Runs before every merge |

## 4. Milestone 2

In this order, unless early users say otherwise:

1. Searchable text made from the redacted picture, because senior courts ask for searchable PDFs
2. Page numbers, bookmarks and splitting of large files
3. A list of every copy made, with return and destruction records, and a safe way to move a case to another PC
4. Password-protected PDFs, attachments, Word, Excel, email and image files
5. A marked-up copy for supervisors
6. A signed installer, an independent security review, and a pilot with permission

**No real document may be used before the steps in section 7 of [THREAT_MODEL.md](THREAT_MODEL.md) are complete.**

## 5. Later ideas

These are written down so the design leaves room for them. None is being built.

| Idea | What it would add | What must come first |
|---|---|---|
| Server controlled by the firm | Shared cases on one managed machine | An independently reviewed offline product |
| Independent verification engine | A second opinion that shares nothing with our code | A supplier with a usable licence, or a separate team |
| Verifiable releases | Customers can confirm that a download matches the published build | Signed and repeatable builds |
| Signed processing reports | Shows which version processed which files, and that the report is unaltered | A signing key and clear wording. It never certifies complete redaction |
| Privacy-preserving AI analysis | Chronologies and summaries made on the PC | A local model that is good enough. Redacted text is not automatically safe for cloud AI |
| Confidential cloud OCR | Stronger models for difficult pages | Everything in [ADR 0013](adr/0013-cloud-is-an-interface-only.md) |
| Remote attestation | The program checks what software a server runs before sending anything | Published server software and a public log |
| Customer-controlled keys | The firm's own account releases a key only to approved software | The firm runs its own key service |
| Stateless processing | Nothing is kept after an answer is returned | Outside evidence that this is true |
| Selected regions only | Sends small crops instead of pages | Caution: an unreadable crop is often the name itself |

### What Apple's approach teaches

Apple's Private Cloud Compute is the model others copy. Devices refuse to talk to servers whose software has not been published in a public log, servers keep nothing after a request, and staff have no way to log in.

It still has limits that Apple states: outsiders cannot prove that the published programs were built from the published source code. In November 2026 a different provider's attested service was breached through a flaw in the software running inside it. So even the strongest version leaves three risks to name: flaws in the software, physical access in the data centre, and failures of the chip maker's security.

An ordinary cloud service with an encrypted connection is not in this category at all, because the provider can read documents while it processes them. Sources are in [research/confidential_computing.md](research/confidential_computing.md).

## 6. Main risks to the plan

| Risk | Early sign | Response |
|---|---|---|
| Real scans are much worse than synthetic ones | Pilot results | Keep full sign-off. Improve the generator from what is learned |
| Our OCR runner takes more work than expected | Slice 3 does not match RapidOCR | Ship RapidOCR and accept its extra packages, or keep it for one release |
| Security software on office PCs blocks the sandbox | Failure on a second, managed PC | Test on one before anything else in slice 1 |
| PySide6 works poorly with screen readers | The decision point | Use WPF. The engine is unaffected |
| Signing off 20,000 pages is too slow in practice | Watching pilot users | Reconsider [ADR 0007](adr/0007-review-gate.md) with evidence |
| Defence firms do not buy | Interviews | Aim first at agencies and prosecutors, who prepare disclosure. Police themselves are out of reach for now, because their policy allows only Adobe's product |

## 7. Work only the owner can do

These do not need code and are best started now:

1. Talk to five to ten firms or agencies about how they redact today.
2. Confirm who owns this work, given study and employment commitments, and move the project out of any employer's storage.
3. Register the company, which code signing requires.
4. Check the product name for trade marks.
