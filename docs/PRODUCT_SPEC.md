# Product specification

Status: **proposed** (24 December 2026). None of this is built yet.

> This product is not authorised for real confidential legal documents until independent security evaluation and the necessary legal and operational approvals are complete.

## 1. What it is

A Windows program that helps a legal team find, review and permanently remove identifying information from very large bundles of documents, without sending anything off the computer.

It is for people who prepare or handle criminal disclosure and similar files: defence firms, prosecutors, and agencies that release documents. Which of these to sell to first is still open ([COMPETITOR_RESEARCH.md](COMPETITOR_RESEARCH.md)).

**It is an assistant with strict record keeping, not an automatic redactor.** It suggests, people decide, and it proves what was done.

### What it should do better than others

1. Treat a person as one target across a whole case, including misspellings, aliases and numbers.
2. Account for every page, and refuse to export until the work is complete.
3. Read the finished file again, with different tools, before letting it go.

### When goals conflict

Earlier goals win: confidentiality, detection, correct removal, clear processing and errors, human review, speed and scale, appearance, room to grow.

## 2. The main journey

1. Create a case. The program starts empty, with no account and no internet.
2. Add the people to protect, with their other names, numbers and pseudonyms.
3. Import a folder. Every file and page appears in a list with a status.
4. Leave it to read the pages. Work survives a restart.
5. Review suggestions, warnings and errors, and draw boxes by hand where needed.
6. Sign off every page.
7. Export. The program builds each file, checks it, and releases only those that pass.
8. Send the redacted files, and keep the internal report inside the case.

## 3. Requirements

**M1** is the first milestone, **M2** the next one. "Later" has no date.

### Import

| No. | Requirement | When |
|---|---|---|
| IMP-1 | Import single PDFs or folders, including subfolders | M1 |
| IMP-2 | Record each file's hash, size and page count, and point out duplicate files and duplicate pages | M1 |
| IMP-3 | Never change, move or rename an original, and notice if one changes later | M1 |
| IMP-4 | List every file that cannot be processed, with the reason: password, damage, empty, over 4 GB, or not a PDF | M1 |
| IMP-5 | Mark each page as digital, scanned, mixed or blank, and each document accordingly | M1 |
| IMP-6 | Warn about hidden text, comments, form fields, attachments, and stored text that does not match the page | M1 |
| IMP-7 | Resume after an interruption without losing or repeating finished work | M1 |
| IMP-8 | Open password-protected PDFs when the user supplies the password | M2 |
| IMP-9 | Accept Word, Excel, email and image files, and attachments inside PDFs | M2 |
| IMP-10 | Suggest what kind of document each one is from its headings, such as a statement or medical record, and let the user correct it. This never changes which checks run | M1 |
| IMP-11 | Warn when a page is blank, or when a picture on it did not load fully | M1 |

### Reading

| No. | Requirement | When |
|---|---|---|
| REA-1 | Read every page on the PC, with positions and confidence for lines, words and characters | M1 |
| REA-2 | Handle turned, tilted, faint and noisy pages, and map every position back to the page | M1 |
| REA-3 | Look for marks that nothing read, and warn about them. This includes faint text, light text on dark, barcodes, QR codes, stamps and photographs | M1 |
| REA-4 | Retry doubtful areas with stronger settings before asking a person | M1 |
| REA-5 | Send anything not read with confidence to a person, handwriting included. The program does not claim to recognise handwriting as such | M1 |
| REA-6 | Offer a local handwriting reader as a hint, if tests show it helps | Later |

### Register of people

| No. | Requirement | When |
|---|---|---|
| REG-1 | Hold for each person: main name, other spellings, aliases, initials, nicknames, identifiers and a fixed pseudonym | M1 |
| REG-2 | Set each person to "protect" or "leave visible", so one person can be redacted and others left | M1 |
| REG-3 | Offer likely variants for approval: surname only, initials, reversed order, without macrons, with double vowels | M1 |
| REG-4 | Never merge two people. Where a mention could be either, show both | M1 |
| REG-5 | Accept the user's own terms and patterns, and case rules such as "always cover the whole line" | M1 |
| REG-6 | Load the register from a file, warn that the file itself stays unencrypted, and never include the register in an export | M1 |

### Detection

| No. | Requirement | When |
|---|---|---|
| DET-1 | Find registered people by exact, normalised, tolerant and contextual matching | M1 |
| DET-2 | Find the New Zealand identifiers in section 4 | M1 |
| DET-3 | Match across line breaks, hyphens, punctuation, macrons and common OCR errors | M1 |
| DET-4 | Suggest names nobody listed, clearly marked as assistance | M1 |
| DET-5 | Store the page, boxes, method, evidence, strength and review status of every suggestion | M1 |
| DET-6 | When the register changes, search the whole case again and show only what is new | M1 |
| DET-7 | Warn when something is covered in one place and visible in another | M1 |

### Review

| No. | Requirement | When |
|---|---|---|
| REV-1 | Show each page with its boxes. Suggested and approved must differ by more than colour | M1 |
| REV-2 | Approve, reject, resize, draw, delete and undo, by mouse or keyboard | M1 |
| REV-3 | Approve one person's mentions together, after showing them all | M1 |
| REV-4 | Require a named person to sign off every page, after it has been displayed ([ADR 0007](adr/0007-review-gate.md)) | M1 |
| REV-5 | Require a separate answer to every warning | M1 |
| REV-6 | Move to the next or previous suggestion. Filter by unreviewed, warning, error, person and document. Search the whole case | M1 |
| REV-7 | Show the exact page that will be exported, with boxes that can be made see-through | M1 |
| REV-8 | Attach a reason code to each redaction | M1 |
| REV-9 | Withhold a whole page, leaving a notice in its place | M1 |
| REV-10 | Produce a marked-up copy for a supervisor | M2 |
| REV-11 | Send a page back to review if anything about it changes, and mark any file already released as out of date | M1 |

### Export and reports

| No. | Requirement | When |
|---|---|---|
| EXP-1 | Build a new PDF from redacted pictures, keeping page order and size | M1 |
| EXP-2 | Fill with solid black, or with a pseudonym the user has approved | M1 |
| EXP-3 | Copy nothing else: no hidden text, details, comments, attachments, bookmarks, forms, scripts or earlier versions | M1 |
| EXP-4 | Export one document or many, under neutral file names whose numbers do not follow the original names | M1 |
| EXP-5 | Build no file until its review is complete, and release none until every check passes. No override | M1 |
| EXP-6 | Check every built file with separate code, and quarantine failures | M1 |
| EXP-7 | Produce an internal report, and a shareable one without names, original file names or original hashes | M1 |
| EXP-8 | Add searchable text made only from the redacted picture | M2 |
| EXP-9 | Add page numbers and bookmarks from checked text, and split files to fit court upload limits | M2 |
| EXP-10 | List every working copy and export, record return or destruction duties, and delete with a record | M2 |

### Everything else

| No. | Requirement | When |
|---|---|---|
| GEN-1 | No network connection while processing, no telemetry, no crash upload | M1 |
| GEN-2 | Encrypt each case separately, delete a case on request, and list any copy that deletion cannot reach | M1 |
| GEN-3 | Keep names, document text and original file names out of logs, error messages and command history. Names and passphrases are typed at a prompt or read from a file | M1 |
| GEN-4 | Offer a command line for importing, processing, reporting and exporting, with boxes loaded from a file. Sign-off and answers to warnings need the window, except in cases marked as synthetic tests | M1 |
| GEN-5 | Work by keyboard alone and with a screen reader | M1 |
| GEN-6 | Use a calm, plain design with no sample cases in the installed program | M1 |
| GEN-7 | Show progress, allow pausing and cancelling, and let the user limit how much of the PC is used | M1 |
| GEN-8 | Run on an ordinary office PC. A graphics card is never required | M1 |
| GEN-9 | At start-up, warn if the drive is not encrypted, if the case folder would be synced, or if Windows Defender may upload files | M1 |
| GEN-10 | Keep copied text out of clipboard history, and hide sensitive windows from screen capture | M1 |
| GEN-11 | Move a case to another PC by a deliberate hand-over step | M2 |

## 4. New Zealand identifiers

Only published rules are used. A check digit changes how strong a suggestion looks. **It never hides one:** in our test, a single misread digit made 98.7% of genuine IRD numbers fail.

| Identifier | Format | Check digit | How it is treated |
|---|---|---|---|
| IRD number | 8 or 9 digits, from 10,000,000 to 200,000,000 | Yes, official | Nearby words matter most |
| Bank account | 2, 4, 7 or 8, and 2 to 4 digits | Yes, official | Old bank codes still accepted |
| NHI number | AAANNNC now, and AAANNAX as well from 1 July 2027 | Yes, from an open-source library. Checked against one example from Health New Zealand | Both formats accepted |
| Business number (NZBN) | 13 digits | Yes, the standard GS1 rule | Can identify a sole trader |
| Driver licence | 2 letters and 6 digits | Not published | Format plus nearby words |
| Police file and event numbers | 131203/1357 and P000123456 | None | Low risk of false hits |
| Phone numbers | Official lengths and prefixes, with +64 | None | Includes older 9-digit mobiles |
| Vehicle plates | Up to 6 characters, including personalised | None | Many false hits, so nearby words are needed |
| Dates of birth | Common date forms, in English and te reo Māori | None | Only near words such as "born" or "DOB" |
| Addresses | Street, unit, rural delivery, PO Box, town and postcode | None | A postcode counts only after a town name |
| Email addresses | Standard form | None | |
| Passport, PRN, charge, court file, firearms licence, MSD, student and ACC numbers | Partly known, some only from examples | Not published | Label required. Marked "possible" |

Two easy ones to miss:

- **A Person Record Number (PRN)** links documents across agencies. One left visible can undo a pseudonym.
- **A Police staff number (QID)** often starts with the officer's initials.

**Names.** Match with and without macrons, double vowels, hyphens and apostrophes. Expect several-word surnames, single names, family name first, and capitals. The original spelling is always displayed.

## 5. Legal facts that shape the product

This is not legal advice. A lawyer should confirm the current wording.

| Fact | Effect on the product |
|---|---|
| Suppression covers any particulars likely to identify a person | The program never says an order has been complied with. It prompts about workplaces, relationships and places |
| Telling one person can count as publication | Failed or unchecked files stay in quarantine |
| Senior courts ask for searchable PDFs | Searchable output is the first job after milestone 1. Until then the limit is stated plainly |
| Police interview transcripts and victim impact statements have copying, return or destruction rules | A copy list and full deletion, M2 |
| Withholding normally needs a recorded ground | Reason codes on each redaction |
| Records should stay complete and unaltered | Originals are never touched, and redactions are visible |

## 6. Words the product uses

- "Suggested", "approved", "signed off", "checked". **Never** "safe", "anonymous", "guaranteed" or "compliant".
- Strength is "exact", "likely misspelling" or "possible", never a percentage.
- Every report and export screen carries this notice:

> This tool removed the items that were approved. It does not prove that nothing was missed. Someone who knows the case may still be able to work out who it is about.

## 7. Speed and size goals

These are targets to test against, not results.

| Goal | Basis so far |
|---|---|
| Read 20,000 pages within a day on a four-core laptop without a graphics card | About 10 hours projected from single-page timing. That is one pass with RapidOCR, without retries, on pages shrunk to 2,000 pixels |
| Stay under 4 GB of memory with default settings | One OCR process peaked at 670 MB |
| Never load a whole bundle into memory | A 1.1 GB file was read using 108 MB, with five of its 650 pages drawn |
| Keep working files to about 1 MB a page | 46 to 952 KB for a stored picture. Finished pages need about as much again |
| Next page appears without a noticeable wait | Drawing a page took 7 to 33 ms |

## 8. Not in the first release

Cloud processing, language models, multi-user servers, macOS and Linux, audio and video, court e-filing, automatic updates, and any promise about handwriting.

## 9. Questions only the owner can answer

1. Which customers come first?
2. Must a person sign off every page, or only flagged pages plus a sample?
3. Should searchable output move into milestone 1?
4. What is the product called, and is the name free to use?
