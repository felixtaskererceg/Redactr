# Competitor research

Checked 24 December 2026, from public pages only. **No product was installed or tested,** so "documented" means the vendor says so. The full notes, with a source for every claim, are in [research/competitors.md](research/competitors.md).

## 1. Main findings

1. **An offline Windows redaction program for law firms is not a new idea.** Philter Desktop already does most of the basics for US$199 a year.
2. **Three gaps look real:** treating one person as a single target across a whole case, proving that every page was processed and signed off, and checking image-only output for missed names.
3. **The evidence of demand is on the disclosing side:** Police, ministries and councils. We found no defence firm or Crown solicitor naming a redaction product.
4. **Acrobat Pro is the one to beat in New Zealand.** Police policy, as current in October 2026, says that only Adobe's product may be used. That binds Police staff, not law firms, but Police could not adopt ours without changing it.
5. **The gaps are closing.** Philter Desktop went from version 1.0 to 1.4 in about four months, and users have already asked it for a sign-off step.

**What this means for us:** offline processing is expected, not special. The product has to win on completeness, person-by-person protection and proof. Interviews with firms would answer the demand question better than more desk research.

## 2. The five products named in the brief

| | Philter Desktop | doc_redaction | Acrobat Pro | Objective Redact | Redactable |
|---|---|---|---|---|---|
| Where documents go | Stay on the PC | Stay on the PC, or go to Amazon if chosen | Desktop program. Where its AI feature runs is not stated | Desktop program. Not stated | **Cloud only** |
| One person across a case | Partly. A name gets the same stand-in everywhere | Partly. A list of names | Partly. Searches a folder | Partly. Rules and batches | Partly. Long term lists |
| Scans | Windows' built-in OCR | Tesseract, others optional | Yes | Yes, engine not named | Yes |
| Handwriting | Its source code says all of it can be missed | Says local methods struggle | Disputed | Not mentioned | A blog mention only |
| Sign-off step | No. Users have asked for it | Not found | By office procedure | Partly | Marketing claim |
| Checks its own PDF output | **No.** Shows "Not checked (PDF)" | Not found | Not found | Not found | Not found |
| Consistent pseudonyms | Yes | Partly | Not found | Not found | Not found |
| Audit report | Yes | Partly | Not found | Marketing claim | Marketing claim |
| Price | US$199 a year | Free (AGPL) | New Zealand price not found | NZ$385 a year | From US$49 a month |

### Philter Desktop: the closest competitor

It offers on-device OCR, a local name model, a separate context for each matter, previews, resuming after interruption, and an audit report. Its source code is open under Apache-2.0.

Limits we found in its own documentation and source:

- A PDF needing OCR on more than 200 pages stops with an error unless the user changes a setting.
- It uses Windows' OCR. In our tests that engine produced no macrons and read nothing on pages turned sideways.
- It cannot re-check its flattened PDFs.
- No New Zealand identifiers are listed.
- It is young, with nearly all recent work by one person.

### doc_redaction

It is strong on review, and can exchange comments with Acrobat. It is AGPL and relies on an AGPL PDF library, so its code cannot be used in a closed product. We studied its documentation and copied no code.

### Adobe Acrobat Pro

It is widely owned, and it is the only product here for which we found published government security testing. It works one document or folder at a time and does not track a person, a page or a case. Police guidance tells staff to use Ctrl-F to find other mentions of a name.

### Objective Redact

It was built in New Zealand and includes New Zealand withholding codes. Many key facts are not public, including its OCR engine, its version and where processing happens.

### Redactable

It is cloud only, with data held in the United States. That rules it out for this purpose.

## 3. Others worth knowing

| Product | Why it matters | Catch |
|---|---|---|
| Veil (Wellington) | Built for official information requests. Claims approval levels, and export blocked when a check fails | Cloud (Australia), and no price published |
| Relativity | Bought by the Serious Fraud Office and the Commerce Commission. Handles very large rule sets | Built for e-discovery teams |
| Nuix | On the Police technology list | Price not found |
| CaseGuard Studio | Handles documents, audio and video | Advertised as local, but its licence says AI analysis sends the whole document to its cloud unless the local model is chosen |
| Occlira | Runs on the PC, with one label per person across a matter, for €149 once | Works offline for 14 days at a time. One user processes each matter. PDFs are limited to 2,000 pages. Users are told to check scans by eye |
| Omitly | Offline, checks its output and stops if the check fails, for A$199 once | Does not find names by itself |

One directory lists 34 redaction products, and about nine are described as local Windows programs. Several were not examined, and one of them could already fill a gap listed here.

## 4. New Zealand evidence

- **Police policy.** The 2023 redaction chapter requires marking up, supervisor sign-off, applying, then cleaning hidden data, with a legal ground for every redaction. It named Acrobat Pro DC as the minimum. The criminal disclosure chapter, as current in October 2026, goes further: "Only Adobe DC Pro 9 or an upgraded version must be used".
- **Police system fault (December 2025).** After a software update, redactions in the Police case system were not processed correctly. News reports put it at 1,037 cases and 1,527 disclosure packages.
- ***R v Johnson* [2023] NZHC 2948.** In about 5,000 pages with 18,000 redactions, a protected witness's name was missed on one document in a rushed batch. A detail removed from a statement stayed visible in an officer's notes.
- **Ministry of Social Development (2025).** Five claimants' names were published by mistake.
- **A council's 2026 tender** for an AI redaction tool ended with no winner. It shows unmet need, but for a larger system than a desktop program.

These show what goes wrong: a missed page, an inconsistent document, and a tool that failed without anyone noticing. They are the reason for the page ledger, the consistency check and the output check.

## 5. Which gaps are real

| Claimed advantage | Verdict |
|---|---|
| Works offline | **Not an advantage.** Several products do |
| Finds names with local AI | **Not an advantage** |
| One person as a single target: aliases, misspellings, OCR errors, numbers | **Real.** No product we read documents all of it. Competitors could add it |
| Every page accounted for, and export blocked until review is done | **Real among offline products** |
| Checks image-only output for missed names | **Real, but worth less than it sounds.** None documents it. In our trial a second reader missed nearly all the same names as the first |
| New Zealand identifiers offline | Real, but easy to copy |
| Reads handwriting | **Do not claim it.** No local model does this reliably. Sending those pages to a person is the honest answer |

## 6. What buyers will expect anyway

Most rivals document these, so a gap here would lose a sale:

- Permanent removal, hidden-data cleaning and untouched originals
- Suggestions to accept or reject, plus manual drawing
- Reason codes on redactions, and a marked-up review copy as well as the final file
- An audit report that leaves out the original text
- Word, Excel and email files, not only PDF. **This is outside milestone 1**
- Page numbering, a free trial, a published price, and a clear list of network activity

## 7. Why a firm might still choose someone else

- Acrobat is often already licensed, and Police may use nothing else.
- Occlira and Omitly are cheap one-off purchases.
- The case may already sit in Relativity or Nuix.
- We have no track record, no independent evaluation and no signed release.

## 8. What we could not check

- **How accurate any of them is.** Philter Desktop and Occlira offer free trials and should be tested on synthetic files before positioning is final.
- **Some pages blocked automated access,** including Adobe's help centre and review sites. Those facts came from search extracts and are marked [S] in the notes.
- **Patents.** IBM holds United States patents on redacting by person. One was read and its first claim looks narrow. Take legal advice before selling there.
- **Our own product name** was not searched, to keep it private. Check it for trade marks before using it publicly.
