# Architecture

Status: **proposed, awaiting approval** (24 December 2026). No product code exists yet. The reasons behind each choice are in the [decision records](adr/README.md), and the measurements are in [FEASIBILITY.md](FEASIBILITY.md).

## 1. The four ideas that shape everything

1. **What the page looks like is the truth.** Text stored inside a PDF can be missing, hidden or wrong. Every page is turned into a picture once, and that same picture is read, reviewed and exported.
2. **Every page is accounted for.** Each page has a recorded status from the moment a file is imported. "Nothing found" and "could not be read" are never confused.
3. **Documents are treated as hostile.** Only locked-down helper programs open them. Those programs have no network, and cannot see other files, the screen or the user's settings.
4. **People decide.** Detection suggests. A person approves, and nothing is released until the required review and checks are done.

## 2. The programs and what each may do

```
 +--------------------------------------------+
 |  WINDOW (PySide6)  or  COMMAND LINE        |  shows pages and suggestions
 +---------------------+----------------------+  never opens a document
                       | typed messages over private pipes
 +---------------------v----------------------+
 |  ENGINE                                    |  keys, encrypted case store,
 |  jobs, matching, review rules, export      |  read-only access to originals
 +----+-----------+-----------+-----------+---+  never parses a document
      |           |           |           |
 +----v----+ +----v----+ +----v----+ +----v----+
 | PDF     | | TEXT    | | NAME    | | CHECKER |
 | READER  | | READER  | | FINDER  | |         |
 | one per | | OCR on  | | page    | | one per |
 | document| | pictures| | text    | | export  |
 +---------+ +---------+ +---------+ +---------+
  sandboxed: no network, files, screen or child programs; limited memory and time
```

| Program | Sees | Protection |
|---|---|---|
| Window or command line | Page pictures, suggestions, and the register while a case is open | No document parser and no network code. Checks sizes and coordinates it receives. Shows document text as plain text only |
| Engine | Keys, case store, file handles to originals | Kept small. No document parser and no network code |
| PDF reader | One document | Sandbox. Receives a read-only handle, not a path. Discarded after each document |
| Text reader (OCR) | Page pictures only | Sandbox. Reused for speed, restarted when the case changes |
| Name finder | The text of one page at a time | Sandbox. Returns positions only. Restarted when the case changes |
| Checker | One exported file, read through the engine | Sandbox. Shares no export code. Returns the file's structure, its decoded pictures and any text in it |

**The sandbox** is LPAC, a strict Windows container for programs. Each worker also gets a hidden desktop of its own, and an identity that cannot use the signed-in user's permissions. LPAC alone was not enough: in testing, a worker could still read the user's list of recently opened files and copy the screen ([ADR 0003](adr/0003-sandbox-document-readers.md)).

**The register of protected people never enters a sandboxed program.** The engine does all matching, on text the workers return.

**Messages between programs** are length-prefixed JSON with raw bytes for pictures, checked against a schema on arrival. Python's pickle and `multiprocessing` are banned across these boundaries, because a hijacked worker could use them to run code in the engine.

## 3. Stages and their interfaces

Each stage sits behind a small typed interface, so a part can be replaced without touching its neighbours.

| Stage | Interface | Takes | Gives back | First version |
|---|---|---|---|---|
| Ingestion | `DocumentSource` | Files or folders | Documents with hash, size, duplicate link, status | Engine |
| Rendering | `PageRenderer` | File handle, page number, resolution | Page picture, page facts, and pictures that failed to load | PDFium in the PDF reader |
| Text extraction | `TextLayerReader` | File handle, page number | Words and character boxes | PDFium in the PDF reader |
| OCR | `OcrProvider` | Picture or region, options | Lines, words, character boxes, confidence, transform | PP-OCRv6 |
| Reconciliation | `PageReconciler` | Picture, text layer, OCR results | Combined readings, how far to trust the text layer, warnings | Engine |
| Entity detection | `Detector` | Readings, case register | Suggestions with evidence | Register, NZ patterns, name model |
| Identity management | `IdentityRegister` | People, names, identifiers | Match terms and pseudonyms | Case store |
| Redaction planning | `RedactionPlanner` | Approved suggestions, page facts | Final pixel boxes | Engine |
| Human review | `ReviewService` | Decisions | New status, list of what still blocks export | Engine |
| Export | `PageFinisher`, `DocumentWriter` | Stored picture, boxes, labels | Finished pages, then a PDF in quarantine | Engine |
| Output verification | `OutputVerifier` | Built file, recorded decisions, signed-off pages | Pass, or a list of failures | Checker, with comparison in the engine |
| Audit reporting | `ReportBuilder` | Case state | Internal and shareable reports | Engine |
| Local persistence | `CaseStore` | Records and pictures | The same, on request | Encrypted SQLite and files |

## 4. Page status

A row is created for every page at import. PDFium and qpdf each count the pages, in separate sandboxed programs. A disagreement is an error, and so is a document with no pages.

| Status | Meaning |
|---|---|
| Pending | Known, not yet processed |
| Rendered | Picture made, stored and hashed |
| Read | Text layer and OCR done, warnings raised |
| Ready for review | Suggestions made |
| Reviewed | A named person signed it off |
| Built | In an output file, still quarantined |
| Released | That file passed every check and went to the user's folder |
| Failed, unsupported, timed out, source changed | Blocks export. Carries a reason code and can be retried |
| Withheld | A person chose to replace the page with a "withheld" notice, with a reason |

**Warnings** sit alongside the status, and each must be answered by a person:

- **Reading:** marks nobody read, doubtful text, a large mark such as a barcode, QR code, stamp or photograph
- **Page:** blank, oversized, or holding a picture that did not load fully
- **File:** hidden content, form fields, annotations, attachments, or stored text that disagrees with the page
- **Decisions:** a box that covers part of a neighbouring line, or something covered in one place and visible in another

Rules enforced in the engine, not only in the window:

1. **No status defaults to "fine".**
2. **Only a person can make a page "Reviewed".** Sign-off needs a one-time code that the engine issues when the window displays the page, so a script cannot sign off pages nobody opened. Scripted sign-off works only in cases marked as synthetic tests when they are created, and every page they export is stamped "TEST".
3. **A sign-off covers one exact finished page.** If a decision, label or picture changes, the page goes back to review, and any file already released is marked out of date.
4. **A document can be built only when every page** is Reviewed or Withheld, has been searched with the current register, and has no undecided suggestion or unanswered warning.
5. **A built file is released only when every check passes.** There is no override.

## 5. From file to text

**Import.** Files are hashed and opened read-only. Originals are referenced by path and hash, not copied, because some criminal documents carry destruction duties and each copy adds to them. If a file changes later, its pages become "source changed". Files over 4 GB are reported as too large, because PDFium cannot read them this way.

**Page picture.** Digital pages are drawn at 300 dpi, and full-page scans at the scan's own resolution within limits. A size cap stops hostile page dimensions. The picture is stored once, encrypted, and never drawn again, so a later update to the PDF library cannot change a reviewed page. The program checks for enough disk space before it starts.

The format is chosen once per page and kept through to export:

| Page | Format |
|---|---|
| Text without photographs | Lossless, 16 greys |
| Photographs, or colour that carries meaning | JPEG, grey or full-colour |
| Already pure black and white | G4, which is lossless for such pages |

**Damaged pictures.** PDFium draws a half-missing picture without any error. The reader therefore tests each picture on the page by itself and reports any that fails.

**One coordinate system.** Every box is in whole pixels of the page picture, measured from the top left, after the PDF's own rotation and cropping. Each OCR result carries the transform back to that picture.

**Reading**, in rising order of effort:

1. Take the PDF's text layer, if there is one. The engine decides how far to trust it, not the program that read it.
2. Run OCR on **every** page, including digital ones, with PP-OCRv6 (tiny detector, small recogniser).
3. Compare the two, then look for marks that nothing explains. One check looks for text-sized marks, lighter or darker than what surrounds them. Another looks for large marks.
4. For doubtful regions only, retry with other detectors, the medium recogniser, higher resolution and contrast repair.
5. Whatever is still doubtful becomes a warning for a person. Handwriting has no detector of its own: it is caught when it reads badly or not at all.

All readings of a region are kept and searched, not only the best one. Skipping OCR on trusted digital pages is a later speed option, once the benchmark shows it is safe.

## 6. From text to suggestions

| Layer | Finds |
|---|---|
| Exact and normalised | Registered names, aliases, addresses and numbers, ignoring capitals, macrons, spacing and punctuation |
| Patterns | New Zealand identifiers, plus the user's own patterns run by RE2, which cannot hang |
| Tolerant matching | Misspellings and OCR errors of registered names of five or more letters |
| Context | Initials, short names and dates, judged by nearby words |
| Name model | Names nobody listed. Suggestions only |

- Results are combined, never voted down. A failed check digit lowers a suggestion's strength and never removes it.
- Each suggestion stores its page, boxes, methods, evidence, strength and review status. Strength is shown in words ("exact", "likely misspelling", "possible"), not as a percentage that looks like a probability.
- Text is joined across line breaks and hyphens before matching, so one name can produce boxes on two lines.
- Starting tolerance, to be tuned on development pages only: 1 edit for 5 to 7 letters, 2 for 8 to 11, 3 for 12 or more.

**The register** holds, per person: main name, other spellings, aliases, initials, linked identifiers, a stable pseudonym, and case rules. People are never merged automatically. When two people share a surname, the suggestion names both and a person decides. Pseudonym numbers are assigned at random, because alphabetical numbering would leak name order.

## 7. From approval to a safe file

**The box** covers the full height of the letters, plus padding, and is rounded out to the picture's 8-pixel grid. The final box is stored once and reused.

**The surroundings are cleaned.** JPEG leaves faint traces of a name beside its box, up to 41 pixels away in testing. On scans, everything within 6 mm of a box is therefore reduced to plain paper and plain ink. Nearby words stay readable, and the traces go. On a photograph the box grows by that distance instead.

**Width can still give a name away.** The gap hints at the name's length, so a person can be set to "cover the whole line".

**The finished page** is the stored picture with its boxes filled, labels drawn and surroundings cleaned. The reviewer works on this page, and can make the boxes see-through to check what is under them. Signing off stores its exact bytes, and those bytes go into the exported file unchanged.

**Building.** A small in-house writer creates a new PDF holding only the finished pages. Nothing is copied from the original: no text, metadata, bookmarks, attachments, forms, scripts or earlier versions.

**Checking.** The built file is read back by a separate program using different code. It is released only if all of these hold:

1. It contains only the expected PDF objects, in one revision, with nothing before or after them.
2. The page count, order and sizes are right.
3. Every approved redaction is covered. The checker works this out from the recorded decisions, not from the boxes the planner made, and each box is exactly black or holds exactly its approved label.
4. Every page matches the one that was signed off. Outside the boxes and their surroundings, it also matches the stored picture. JPEG pages are allowed a small fixed difference here.
5. No text can be extracted.
6. Fresh OCR, with a different detector and a different recogniser, finds no protected name, address or number, except where a reviewer decided to leave that person visible at that place.
7. That OCR really did read the page: text found outside the boxes the first time must be found again.
8. The search for unexplained marks finds nothing new.

A file that fails stays in quarantine inside the case store. A pass applies only to a file with that exact hash, and the released copy is hashed again.

**File names** are neutral, such as `DOC-0012_redacted.pdf`. Numbers are random or follow an order the user sets. They never follow file-name order, because folders are often sorted by surname.

**Reports.** The internal report stays in the case and may contain sensitive detail. The shareable report has document numbers, page counts, reason codes, output hashes, versions and limitations, with no names, original filenames or original hashes.

## 8. Storage and keys

- **One folder per case** under `%LOCALAPPDATA%`, with a random name. The program refuses to use a synced folder such as OneDrive.
- **Everything in that folder is encrypted:** the database, page pictures, search index, checkpoints and quarantined exports. The search index lives inside the database.
- **Each case has its own random key,** which is itself stored only in encrypted form, twice. One copy is for daily use and needs both the passphrase and a secret that Windows keeps outside the case folder. The other is for recovery, and opens with a key the firm keeps offline.
- **The recovery copy is saved where the firm chooses,** never in the case folder.
- **Deleting a case** destroys its files, its encrypted keys and the secret Windows held. An old copy of the folder cannot then be opened with the passphrase. The firm's recovery copy would still open it, so the program lists that as something else to destroy. Deleting does not reach originals or released files.
- **Moving a case to another PC** is a deliberate hand-over. The new PC makes a one-time key, and the case key is encrypted to it.

## 9. Jobs, scale and recovery

- The unit of work is one stage of one page, saved in a single transaction. After a crash or power cut, unfinished work restarts and finished work is kept.
- Queues are bounded, and concurrency, memory and time limits are configurable. A worker that stalls is stopped, its page is marked, and the job continues.
- Files are read through a handle, a page at a time. In testing, a 1.1 GB file needed 108 MB of memory.
- The window loads only the pages on screen, plus a few either side.
- Results record the exact versions of the programs and models that made them.

## 10. The brief's candidate stack, and where this differs

| Suggested | Decision | Why |
|---|---|---|
| Python engine | **Keep**, version 3.14 | Best library support, full bug fixes, all parts available |
| pypdfium2 | **Keep**, sandboxed | Accurate and permissively licensed, but its own maintainers warn against untrusted files without a sandbox |
| pikepdf | **Keep**, for checking and page facts only, without its lxml dependency | The checker stays independent if the writer is separate. lxml carries an LGPL library and is not needed for this work |
| PaddleOCR | **Change**: use its PP-OCRv6 models through ONNX Runtime and a small runner of our own | PaddlePaddle has no Python 3.14 build, and the package pulls in model-download services |
| Tesseract baseline | **Keep** as a comparison and second opinion | Weaker on most damaged pages, but better at macrons on photocopies |
| OpenCV | **Keep**, without its FFmpeg video library | Not needed, and LGPL |
| Presidio | **Drop** as a dependency; compare against it in tests | No New Zealand patterns, and it discards results that fail a check |
| SQLite | **Keep**, in an encrypted build | The register is the most sensitive data in the product |
| PySide6 | **Keep**, `PySide6-Essentials` only, after a gate test | Even this package contains GPL-only files, so the build ships an approved list and nothing else |
| pytest, Hypothesis | **Keep** | |

## 11. Reserved for later, with no code now

Any future remote processing would have to fit the existing `OcrProvider` interface. Three data fields are reserved: where each result was produced (only "this device" is accepted), a per-case rule on data leaving the device (set to "never"), and an empty slot for external evidence. See [ADR 0013](adr/0013-cloud-is-an-interface-only.md).

## 12. Open technical questions

| Question | How it will be settled |
|---|---|
| Does the sandbox work beside ordinary office security software? | First test of slice 1, on a second PC. It has only been tried on one |
| How far do traces reach on output from real scanners? | Slice 3, with scans made for the purpose |
| Is the tiny detector still the better default on unseen pages? | Held-out benchmark |
| Two OCR workers with two threads each, or one with four? | Throughput test on this laptop |
| Can the Windows graphics layer be blocked for workers? | Investigate during hardening. Optional extra |
| Does PySide6 work acceptably with screen readers? | Gate test against WPF before window work |
