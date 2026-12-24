# Feasibility results

What was measured before any product code was written, on 24 December 2026. The scripts are in [research/spikes](../research/spikes/README.md).

## Read this first

- **Everything is synthetic.** The test set is six invented pages: 840 words, holding 82 protected mentions (names, addresses, phone numbers, dates of birth and similar). Each page was also damaged in several ways. Smaller sets were made for single questions, and are described where they are used.
- **These are development results.** The same pages were used to choose settings, so the figures flatter the design. They say nothing reliable about real disclosure.
- **The numbers are small.** One page can move a percentage by ten points or more, and in one case below it did.
- **Not tested:** real handwriting, real photographs or stamps, dense tables, real scanner output, or any bundle of real size.

Test machine: Windows 11 Pro laptop, Intel i5-1135G7 (4 cores, 8 threads), 40 GB memory, no usable GPU.

## 1. Reading damaged pages

OCR works in two steps. A **detector** finds where text is on the page, and a **recogniser** reads the letters. Each comes in several sizes. The PP-OCR rows were run with the RapidOCR package, which shrinks pages to 2,000 pixels on the long side before reading them.

"Found" means the text read at the mention's true position is at least 84% the same as the real text, ignoring capitals, macrons and punctuation. "No box" counts mentions the engine did not notice at all, and gave no warning about.

| Reader | Ordinary scan | Faint scan | Photocopy | No box (photocopy) |
|---|---|---|---|---|
| **PP-OCRv6: tiny detector, small recogniser (chosen default)** | 100% | 100% | 96.3% | 0 of 82 |
| PP-OCRv6: small detector, small recogniser | 100% | 100% | 81.7% | 13 of 82 |
| PP-OCRv6: medium detector, medium recogniser | 100% | 100% | 89.0% | 0 of 82 |
| PP-OCRv5 Latin, Baidu's current file, v6 tiny detector | 100% | 100% | 93.9% | 0 of 82 |
| PP-OCRv5 Latin, older converted file, v5 detector | 96.3% | 97.6% | 87.8% | 0 of 82 |
| Tesseract 5.5.4, English and Māori | 95.1% | 1.2% | 79.3% | 13 of 82 |
| Tesseract after contrast repair | 96.3% | 82.9% | 79.3% | 13 of 82 |
| Windows built-in OCR | 100% | 96.3% | 76.8% | 19 of 82 |

On pages turned 90 degrees, PP-OCRv6 found 100%, Tesseract 98.8% and Windows 0%.

**An OCR engine can skip a whole page and report nothing.** On one photocopied job sheet set in Courier, the small detector returned no text and no error, although a person can read the page. That page accounts for 13 of its 15 misses, and for most of the gap between the first two rows. The choice of default therefore needs confirming on held-out pages.

Contrast repair rescued Tesseract on faint scans and made no useful difference to PP-OCR.

**A second reader helps less than expected.** On photocopies the default reader missed 3 of 82 mentions. Four of five other readers missed the same three, and the fifth found one of them.

### Checking for ink nobody read

This check uses no OCR. It looks for marks on the page that no text box covers.

- On the skipped page it flagged 22 of the 24 protected words.
- When one line of OCR output at a time was hidden, it noticed 364 of 365 hidden lines with the default reader and 320 of 320 with the small one.
- On every other page it raised between 0 and 8 small false flags.

**It has blind spots.** One more page, full of awkward items, was tried clean, as an ordinary scan, as a faint scan and as a photocopy. The first check passed every barcode, QR code and photograph without a flag. Two more checks were then tried: one compares text-sized marks with their own surroundings, and one looks for large marks.

| Items on that page, over the four versions | Read by OCR | First check | Surroundings check | Large-mark check |
|---|---|---|---|---|
| Light text on dark or grey, and faint text on grey (20) | 15 | 5 | **18** | 13 |
| QR codes, barcodes, a dense 2D code and a photograph (24) | 0 | 0 | 7 | **24** |

- The two light-text cases that no check found had been wiped out by the photocopying itself.
- **Cost:** on the ordinary test pages the large-mark check raised 5 to 9 false flags on each faint page and none elsewhere. The surroundings check raised 26 on one faint page, 6 on one photocopy and none on the other 16.

### Macrons

| Model | Macron vowels it can output (of 10) |
|---|---|
| PP-OCRv6 tiny, small, medium | 10 |
| PP-OCRv5 Latin, Baidu's current file (836 characters) | 10 |
| PP-OCRv5 Latin, the copy RapidOCR downloads (502 characters) | 3 |
| PP-OCRv5 English | 0 |
| PP-OCRv5 Chinese server | 5 (no capitals) |
| Tesseract Māori, Tesseract Latin | 10 |
| Tesseract English | 0 |
| Windows built-in OCR | None produced; it wrote "Ä" instead |

**Two different models share the name "PP-OCRv5 Latin".** Exact matches on ordinary scans were 100% with the current file and 70.7% with the older one. Models must be pinned by hash, and their character lists checked when the product is built.

Being able to output a macron is not the same as reading one. On the photocopy set PP-OCRv6 got about 40% of macrons right, so matching must ignore them.

## 2. Speed and memory

One OCR process, nothing else running. The last column multiplies the per-page time by 20,000. It is a projection, not a measured run.

| Models (detector, recogniser) | Seconds per page | Peak memory | 20,000 pages (projected) |
|---|---|---|---|
| Tiny, tiny | 1.12 | 650 MB | 6 hours |
| **Tiny, small (default)** | 1.87 | 670 MB | 10 hours |
| Small, small | 2.40 | 829 MB | 13 hours |
| Medium, medium | 33.1 | 1,382 MB | 184 hours |

Eight threads were no faster than four. The medium model is only practical for selected regions.

Drawing a page took 7, 17 and 33 ms at 100, 200 and 300 dpi. Opening a 3,000-page synthetic PDF, made by repeating six pages, was near instant. Memory stayed under 100 MB while text was read from 300 of its pages. A 1.1 GB file is covered in section 7.

## 3. Finding a known person

The test measured how many of a person's name words had at least 99.5% of their ink covered by the proposed box. The register held 15 people. Titles and single-letter initials were left out of the score.

| Method | Ordinary scan | Faint scan | Photocopy |
|---|---|---|---|
| Exact full name | 43.4% | 43.4% | 31.3% |
| Each name part, ignoring capitals and macrons | 98.0% | 97.0% | 76.8% |
| Name parts plus limited spelling tolerance | 99.0% | 98.0% | 91.9% |
| The row above, with rough boxes and no padding | 20.2% | 19.2% | 20.2% |

- **Box position matters as much as detection.** In the last row the right names were found, but the boxes left part of most of them showing.
- **Still missed:** initials such as "RS", short names such as Kiri and Bec, and badly damaged words.
- **False hits:** 97 words in total, over 15 people and 18 pages.

## 4. Finding names nobody listed

Share of name words labelled as a person, on perfect text. The groups are tiny, so treat the differences as direction only.

| Model | All | Māori names | Anglo and Irish names | All, on photocopy | Time per page |
|---|---|---|---|---|---|
| spaCy small | 59% | 62% | 54% | 48% | 56 ms |
| spaCy large | 82% | 83% | 69% | 71% | 65 ms |
| GLiNER PII edge | 65% | 55% | 85% | 40% | 78 ms |
| GLiNER PII base | 48% | 35% | 85% | 44% | 230 ms |

None is good enough to rely on. Automatic name detection can suggest names. It cannot show that none were missed.

## 5. How PDFium treats awkward files

| Case | Result |
|---|---|
| Position of digital text | Correct for all 166 protected words, and in all 8 crop and rotation combinations |
| Form fields | Not drawn unless form support is switched on, and never in the extracted text |
| Free-text annotations | Drawn, but not in the extracted text |
| Invisible, white, tiny, off-page and hidden-layer text | Extracted, but not visible |
| Sticky-note text and hidden annotations | Neither drawn nor extracted |
| Missing or broken page content | **Draws a blank page with no error** |
| Truncated, empty, non-PDF or password-protected file | Clear error |
| Owner password only | Opens normally |
| Enormous page size | Needs our own size limit |

So extracted text and visible text can disagree in both directions, and a blank page can mean a failure.

**Damaged pictures fail silently too.** Twelve kinds of damage were tried on a picture inside an otherwise good page. PDFium reported no error for any of them. A JPEG cut in half came out half grey, two others came out half black, and six drew nothing at all.

- Fetching each picture by itself, checking its length and decoding JPEGs strictly caught 7 of the 12.
- Two more can be caught by looking for a missing picture and for a picture of one flat colour. These checks were not tried.
- The last three, such as damage in the middle of a picture, lost a few letters or left visible noise, and passed every check.

## 6. Rebuilding pages as images

Size per A4 page in KB. G4 is one-bit black and white.

| Page | Lossless | Lossless, 16 greys | JPEG quality 60 | JPEG quality 80 | G4 |
|---|---|---|---|---|---|
| Clean text, 200 dpi | 67 | 47 | 131 | 163 | 12 |
| Clean text, 300 dpi | 110 | 79 | 245 | 298 | 17 |
| Noisy scan, 200 dpi | 2,197 | 488 | 241 | 441 | 12 |
| Noisy scan, 300 dpi | 4,590 | 1,224 | 671 | 968 | 18 |

No single format suits every page, so the format is chosen page by page.

- **Lossless output** decoded pixel for pixel to the redacted image: zero inside the box, and no text characters in the file.
- **JPEG output** is only exact if boxes line up with JPEG's 8-pixel blocks. Ordinary colour JPEG (4:2:0) stores colour at half detail, so its colour blocks cover 16 by 16 pixels. Full-colour JPEG (4:4:4) does not. Without alignment, 224 of 225 colour boxes (quality 80) held pixels that were not pure black. With alignment, none of 225 did, for grey and for full-colour (4:4:4) JPEG. Ordinary colour never became exact, so it is ruled out.
- **The structure check** caught added metadata, an attachment, a private data key and an appended revision, with no false alarms on good files.

### Storing the reviewed picture

Keeping one stored picture for reading, review and export means nothing is redrawn after review.

| Page | 256 greys, per page | 16 greys, per page | 16 greys, 20,000 pages (projected) |
|---|---|---|---|
| Clean text, 300 dpi | 149 KB | 77 KB | 1 GB |
| Ordinary scan, 300 dpi | 4,734 KB | 952 KB | 18 GB |
| Faint scan, 200 dpi | 2,406 KB | 722 KB | 14 GB |
| Photocopy, 200 dpi | 98 KB | 46 KB | 1 GB |

Reading the 16-grey pictures found the same protected mentions as reading the originals: 82, 82 and 79 of 82 on the three damaged sets. Macrons read correctly fell slightly on two sets, from 37 to 36 and from 19 to 16, out of 40.

### Traces left beside the box

JPEG spreads each letter's effect across its block, so a tight box over a scanned name leaves faint traces outside it. Two pages identical except for a same-width name were compared. A figure of 0 means nothing outside the box differed.

| Source image | No margin | Whole 8-pixel blocks | Whole 16-pixel blocks | 16-pixel blocks plus 2 pixels |
|---|---|---|---|---|
| Black ink | 60 of 60 differ | 0 | 0 | 0 |
| Blue or red ink, 4:2:0 colour | 60 of 60 | 60 of 60 | 60 of 60 | 0 |
| Blue or red ink, 4:4:4 colour | 60 of 60 | 0 | 0 | 0 |

Viewing the page in grey shrinks the colour traces but does not remove them.

**Scans saved more than once are worse.** Real files are often saved, moved, resized or straightened several times. Seven such histories were tried, in black and in blue ink, on white and on grainy paper. Traces of black ink stayed within 18 pixels, but traces of blue ink reached 41. Whole blocks plus two pixels would not have covered them.

A different cure worked better: near the box, reduce the page to plain paper and plain ink. The figures count comparisons, out of 1,680, that still differed just outside a box with a two-pixel margin.

| Treatment | Black ink (840) | Blue ink (840) | Most pixels that differed |
|---|---|---|---|
| None, stored in 16 greys | 809 | 822 | 416 |
| Light pixels turned to paper | 0 | 242 | 15 |
| **Plain paper or plain ink (chosen)** | **0** | **74** | **3** |

These tests show that traces exist and how far they reach. They do not measure how easily a name could be recovered from a real, noisy scan.

## 7. Containing the PDF reader

A test program tried to break out under each level of restriction. "Yes" means the attempt succeeded.

- A **job object** is a Windows limit on what a program may use, such as memory.
- **AppContainer** is Windows' container for untrusted programs. **LPAC** is its stricter form.
- **LPAC with extras** adds a hidden desktop and an identity that cannot use the signed-in user's permissions.

| Attempt | No sandbox | Job object only | AppContainer | LPAC | **LPAC with extras (chosen)** |
|---|---|---|---|---|---|
| Connect to the internet | Yes | Yes | Blocked | Blocked | Blocked |
| Send UDP and get a reply | Yes | Not run | No reply | Blocked | Blocked |
| Look up a web address | Yes | Yes | Blocked | Blocked | Blocked |
| Reach other programs on this PC by network | Yes | Yes | Blocked | Blocked | Blocked |
| Read another case's file | Yes | Yes | Blocked | Blocked | Blocked |
| List the user's folders | Yes | Yes | Blocked | Blocked | Blocked |
| Start another program | Yes | Blocked | Blocked | Blocked | Blocked |
| Use 3 GB of memory | Yes | Blocked | Blocked | Blocked | Blocked |
| Read the user's list of recently opened files | Yes | Yes | **Yes** | **Yes** | Blocked |
| Copy a picture of the screen | Yes | Yes | **Yes** | **Yes** | Blocked |
| Draw a PDF and run OCR (its actual job) | Yes | Yes | Yes | Yes | Yes |

No administrator rights were needed.

- **What the worker can still reach:** settings that apply to the whole PC, including the list of user accounts. With the extras it could not open the clipboard, return to the user's desktop or create a temporary file.
- **What did not work:** Python would not start in LPAC without permission to read the registry, where Windows keeps settings. Blocking the Windows graphics layer also stopped the program from starting, and the cause is not known.
- **Tried on one PC only.** Security software on an office PC may behave differently.
- **One identity per worker** costs about 15 ms to create and 6 ms to delete, and left nothing behind.
- **A standalone build works.** The worker, frozen with PyInstaller on Python 3.14, passed the same checks under plain LPAC. It crashed on the first macron until UTF-8 mode was switched on at build time. The extras have not been tried with it.

### Large files

A 1.1 GB, 650-page PDF was read inside LPAC through a read-only handle, with memory limited to 600 MB.

- It opened in 1 ms and drew about 130 ms a page at 300 dpi, with the right content, using 108 MB at most.
- The reader could not open the file by its path or write to it, and no other program could change the original meanwhile.
- PDFium refused a valid file of over 4 GB through a handle. A 3.97 GB file worked. Larger files will be reported as too large.

## 8. Encryption

- Two encrypted forms of SQLite both kept names out of the file on disk, and both detected a single flipped bit.
- AES-GCM ran at 581 MB per second.
- Windows key protection (DPAPI) worked, and refused the wrong secret.
- The `cryptography` library supplies both the passphrase hashing (Argon2id, 0.09 s) and the standard recovery-key scheme (HPKE, RFC 9180). It rejected tampered data. Nothing has to be invented.

### Two leaks that encryption does not stop

- **Error messages.** Eleven ordinary Python errors were caused with an invented name in the data. Five repeated the name in the message, and ten carried it somewhere in the error. Logs must therefore hold our own codes, never an error's text.
- **Markup in document text.** By default, a Qt label treated text as markup and loaded a picture file named inside it. Text from a hostile document could make the window open a file or contact another computer. Set to plain text, the label did nothing.

## 9. Size of the program

| Part | Size |
|---|---|
| Sandboxed worker, including the small OCR models and without the unused video library | 265 MB |
| Minimal window program, as built | 98 MB |
| The same, without networking, software graphics and translation files | 59 MB |

These share many files, so an installed product would be smaller than the sum.

### Leaving networking and unwanted licences out

- **Networking.** Fifteen planned packages were each given a small job with Python's networking modules blocked. Fourteen worked. RapidOCR failed, because it needs a web client.
- **Qt.** `PySide6-Essentials` contains 24 program files from modules that Qt offers only under the GPL or a paid licence. The trial window contained none of them.
- **lxml.** Its Windows build has the LGPL library iconv linked in. pikepdf did the checker's kind of work (opening a file, listing objects, reading images and attachments) without ever loading lxml.
- **Name model.** The `tokenizers` package, which GLiNER needs, declares 16 further packages including a web client. It worked without any of them.

## 10. New Zealand check digits

The rules were coded independently, and all 17 checks passed. How well founded each one is differs:

- **IRD and bank account numbers:** official rules, tested on official samples.
- **NHI numbers:** the rule comes from an open-source library, because the official standard could not be opened. It agreed with published test numbers and with one example from Health New Zealand.
- **Business numbers (NZBN):** the standard GS1 rule, tested on a number we made up. The Companies Office's own sample fails the rule, so it is probably a placeholder.

A passed or failed check says less than it seems:

- About 10% of random in-range numbers pass the IRD check, and 9% pass the older NHI check.
- **98.7% of genuine IRD numbers fail the check after one digit is misread.** A failed check must never hide a candidate from the reviewer.

## 11. What none of this shows

- Accuracy on real disclosure, or on anyone's handwriting.
- That 20,000 pages process without failure. The longest real run was far shorter.
- That the sandbox resists a skilled attacker, or works beside other security software. It blocked the attempts listed on one PC, and no more is claimed.
- That a person cannot be identified from what remains on the page.
