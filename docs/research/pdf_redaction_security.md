# PDF libraries and the security of PDF redaction

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

State as at 2026-12-24.

**Tags.** [V] read in a primary source I opened. [S] secondary source, vendor claim or search excerpt. [U] unverified or from memory. [M] my own synthetic in-memory measurement. [C] measured in our own trials on pypdfium2 5.16.0. Items under "Inferences" are my reasoning, not sourced facts.

**How sources were read.** PDFs were read from extracted text. Web pages came through a tool that returns a model-written extract, so re-check any web quote before publishing it.

## Bottom line

1. Building a new PDF from redacted page images removes the hidden-data class of failure. It does **not** remove the width leak, JPEG residue outside the box, visible clues, or missed detections.
2. A tight box in running text can leak roughly 5 to 8 bits about a name, even as pixels, to a reader who knows the font and layout. Picking one of ten names takes only 3.3 bits. Less-informed attackers did far worse in one test, but parties to a criminal matter may hold both the shortlist and a similar document.
3. pypdfium2 + pikepdf/qpdf is a closed-source-compatible stack. PyMuPDF, Ghostscript, iText, borb and now PDFsharp are not, without a paid licence.
4. PDFium must run in a sandboxed, disposable process. Its own Python maintainers say not to expose it to untrusted input otherwise.

---

## 1. Which PDF libraries can a closed-source, offline Windows product ship?

### Takeaway
Render with PDFium, inspect structure with qpdf/pikepdf, and write the output with a very small in-house writer or img2pdf. Budget for shipping PDFium security updates outside the normal release cycle.

### Cited Findings

| Library | Version (date) | Licence | Closed-source use | Windows / Python | Security and maintenance |
|---|---|---|---|---|---|
| [pypdfium2](https://pypi.org/project/pypdfium2/) [V] | 5.16.0 (2026-12-21) | BSD-3-Clause, Apache-2.0, plus dependency licences | Yes, ship all notices | win32, amd64, arm64; >=3.6 | PyPI provenance on all 23 files |
| [PDFium](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/LICENSE) [V] | build 8216 in the above | BSD-3-style + Apache-2.0 | Yes | via pypdfium2 | 146 [NVD](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=PDFium) records, 34 in 2026 |
| [pikepdf](https://pypi.org/project/pikepdf/) [V] | 10.19.0 (2026-12-23) | [MPL-2.0](https://raw.githubusercontent.com/pikepdf/pikepdf/main/LICENSE.txt) | Yes; publish changes to its own files | amd64, arm64; >=3.11 | One maintainer; provenance on all files |
| [qpdf](https://github.com/qpdf/qpdf/releases) [V] | 12.4.4 (2026-12-20) | [Apache-2.0](https://raw.githubusercontent.com/qpdf/qpdf/main/LICENSE.txt) | Yes | bundled in pikepdf | [9 advisories fixed in 12.4.4](https://qpdf.readthedocs.io/en/stable/release-notes.html), including use-after-free; [OSS-Fuzz](https://raw.githubusercontent.com/google/oss-fuzz/master/projects/qpdf/project.yaml) |
| [PyMuPDF](https://pypi.org/project/PyMuPDF/) [V] | 2.3 (2026-12-18) | **AGPL-3.0 or Artifex commercial** | [Paid licence required](https://artifex.com/licensing) | amd64, arm64; >=3.11 | MuPDF: 73 NVD records; OSS-Fuzz |
| [Poppler](https://poppler.freedesktop.org/) [V] | 26.12.0 (2026-12-03) | **GPL-2 or later; xpdf-derived parts GPL-2 or GPL-3** [S] ([Debian record](https://metadata.ftp-master.debian.org/changelogs/main/p/poppler/unstable_copyright)) | Not by linking | not checked | 145 NVD records; OSS-Fuzz |
| [pdfminer.six](https://pypi.org/pypi/pdfminer.six/json) [V] | 20260107 | MIT | Yes | pure Python; >=3.10 | **Four [CVEs from Dec 2026](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=pdfminer) with no fixed release**; earlier pickle code execution (CVE-2025-64512) |
| [pdfplumber](https://pypi.org/pypi/pdfplumber/json) [V] | 0.11.11 (2026-11-21) | MIT | Yes | >=3.8 | Pins `pdfminer.six==20260107`, so inherits those CVEs |
| [pypdf](https://pypi.org/project/pypdf/) [V] | 7.4.2 (2026-12-19) | BSD-3 | Yes | pure Python; >=3.10 | 87 NVD keyword records; those I read were denial of service; no OSS-Fuzz project found |
| [ReportLab](https://pypi.org/project/reportlab/) [V] | 5.2.0 (2026-12-22) | BSD (LICENSE file not opened) | Yes | >=3.10 | [`rl_safe_eval` sandbox bypass](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=reportlab) CVE-2026-157026 (before 5.1.0) and code execution CVE-2023-33733; no provenance |
| [img2pdf](https://pypi.org/project/img2pdf/) [V] | 0.6.3 (2025-11-05) | [LGPL-3.0](https://raw.githubusercontent.com/josch/img2pdf/main/LICENSE) | Yes, if users can replace it | >=3.5 | No release for 13 months |
| [borb](https://pypi.org/project/borb/) [V] | 3.0.9 (2026-08-03) | **AGPL or commercial** | Paid licence | - | - |
| [Ghostscript](https://www.ghostscript.com/releases/index.html) [V] | 10.08.1 (2026-12-09) | **AGPL or commercial** | Paid licence | - | 201 NVD keyword records; OSS-Fuzz |
| [PdfPig](https://www.nuget.org/packages/PdfPig) (.NET) [V] | 0.1.16 (2026-08-22) | Apache-2.0 | Yes | - | - |
| [PDFsharp](https://docs.pdfsharp.net/General/License/License.html) (.NET) [V] | 6.5.1 (2026-12-14) | **AGPL or commercial since 6.5.0; previously MIT** | Paid licence | - | Some project FAQ pages still say MIT |
| [QuestPDF](https://raw.githubusercontent.com/QuestPDF/QuestPDF/main/LICENSE.md) (.NET) [V] | 2026.9.2 (2026-11-12) | Source-available | Free only under USD 1M revenue | - | - |
| [iText](https://raw.githubusercontent.com/itext/itext-dotnet/develop/LICENSE.md) (.NET) [V] | 9.8.2 (2026-12-17) | **AGPL or commercial** | Paid licence | - | - |

**pypdfium2 and PDFium specifics**

- **Untrusted input.** The maintainers write that you "should not expose (py)pdfium to untrusted input in any case, at least not in an unsandboxed environment" [V] ([changelog](https://raw.githubusercontent.com/pypdfium2-team/pypdfium2/main/docs/devel/changelog.md)).
- **Patch lag.** PDFium updates in pypdfium2 were 33 to 52 days apart from August to December 2026 [V] ([changelog](https://pypdfium2.readthedocs.io/en/stable/changelog.html)). In the last gap NVD published six PDFium CVEs [V]. Of the 16 published since 29 August, 15 score 8.8 [V] ([NVD](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=PDFium)). I did not establish which need V8 or XFA.
- **Faster source.** pdfium-binaries builds weekly, is not affiliated with Google, and publishes build attestations [V] ([README](https://raw.githubusercontent.com/bblanchon/pdfium-binaries/master/README.md), [releases](https://github.com/bblanchon/pdfium-binaries/releases), [pypdfium2 README](https://raw.githubusercontent.com/pypdfium2-team/pypdfium2/main/README.md)).
- **V8/XFA.** Off in default wheels; only present if a V8 build is requested [V] ([README](https://raw.githubusercontent.com/pypdfium2-team/pypdfium2/main/README.md)).
- **Threads.** "None of the PDFium APIs are thread-safe" [V] ([fpdfview.h](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/public/fpdfview.h)). Parallel calls are unsafe even on different documents; use processes [V] ([API docs](https://pypdfium2.readthedocs.io/en/stable/python_api.html)).
- **Forms and annotations.** Forms draw only if `init_forms()` was called before pages are opened [V] ([API docs](https://pypdfium2.readthedocs.io/en/stable/python_api.html)). Popup annotations are never drawn [V] ([fpdfview.h](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/public/fpdfview.h)). Form values stay absent from extracted text, and free-text annotations render but are not extracted [C].
- **Hidden layers and invisible text.** The renderer honours layer visibility and skips render mode 3 [V] ([source](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/core/fpdfapi/render/cpdf_renderstatus.cpp)). Text extraction checks neither [V] ([source](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/core/fpdftext/cpdf_textpage.cpp)). Our trials agree [C].
- **Character boxes.** Tight by default; `loose=True` covers the font bounds [V] ([source](https://raw.githubusercontent.com/pypdfium2-team/pypdfium2/main/src/pypdfium2/_helpers/textpage.py)). Units are PDF user space, and characters outside the crop box are included [V] ([fpdf_text.h](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/public/fpdf_text.h)). ActualText gets artificial boxes made by dividing the object evenly [V] ([source](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/core/fpdftext/cpdf_textpage.cpp)).
- **Mixing engines is risky.** PDFium truncates fractional glyph widths, so boxes from one engine can drift on another's rendering. One project found fractional widths in 25 of 99 real documents [S] ([issue](https://github.com/TensorGreed/burrow/issues/291)).
- **Memory.** PDFium issue 669, some page memory is "only released when the document is released" [V] ([tracker](https://groups.google.com/g/pdfium-bugs/c/KO4Id_s4w-c)). The report dates from 2017; current status not checked.

### Inferences
- Run rendering in a low-privilege process with no network access, and restart it every few hundred pages. That covers memory growth, crashes and exploit containment together.
- Verify attestations and pin hashes at build time. Keep the ability to swap the PDFium binary without a full product release.
- Do not feed untrusted files to pdfminer.six or pdfplumber until fixed releases exist.

### Gaps
- Poppler's licence comes from Debian's copyright record, not Poppler's own files. ReportLab's licence is as stated on PyPI; its LICENSE file could not be opened.
- PDFium's fuzzers exist in its tree ([35 targets](https://pdfium.googlesource.com/pdfium/+/refs/heads/main/testing/fuzzers/) [V]), but I found no PDFium source saying where they run continuously.
- .NET wrappers for PDFium: not checked.

---

## 2. How does redaction fail, and what survives rasterisation?

### Takeaway
Rasterising is necessary for hidden data and insufficient for everything visible. Box geometry needs its own policy.

### Cited Findings

**Width and glyph position**

| Study | Setting | Result |
|---|---|---|
| Bland, Iyer, Levchenko, PoPETs 2023 [V] ([paper](https://petsymposium.org/popets/2023/popets-2023-0069.pdf)) | 235,560 names, 12 pt Times New Roman | Unrasterised: 2,017 distinct widths, about 11 bits. **300 dpi: 252 widths, about 8 bits. 600 dpi: 377 widths, about 8.6 bits** |
| Vasa, preprint, Dec 2026, not peer reviewed [V] ([paper](https://www.preprints.org/manuscript/202612.0270)) | Burned-in pixel boxes; attacker knows the exact font and layout, so an upper bound | 4.58 to 7.70 bits by font. True name in the top 10 in 50.2% of cases, against 5.9% without the box (50,000 names). On real page layouts with 1,000 names: 94.5%, or 74.6% if the font is unknown. **A looser check on original names found only 0.06 to 0.42 bits** |
| Kumar, preprint, Dec 2026 [V] ([paper](https://arxiv.org/abs/2612.30426)) | Flattened solid black box, 500 names, 22 pt | 98.26% of candidates eliminated, 8.68 left on average (6.09 bits); 3.56 bits if measured only to within 3 px |

- PoPETs: rasterising "increases the security of redactions but does not remove information leaks". The leak is the gap between the surviving neighbours, not only the box. None of the non-rasterising tools tested fixed it. Documents that Acrobat had OCRed *before* redaction still leaked [V] (same paper).
- **Padding is weaker than it looks.** Snapping to a 16 px grid still left 2.19 bits; 64 px left 0.67 bits at ten times the area. Padding to 128 px classes averaged 0.08 to 0.305 bits, but unusual names could still leak up to 18.72 bits. Only a field-wide box that fits every candidate reached zero [V] ([Vasa](https://www.preprints.org/manuscript/202612.0270)).
- **Re-release.** Fresh random padding each time raised leakage from 0.599 to 1.837 bits over five releases. Reusing the stored mask added nothing [V] (Vasa).
- **What reached zero in running text:** a constant-width bar with the following text shifted to suit [V] ([Kumar](https://arxiv.org/abs/2612.30426)).
- **Recommended mitigations.** PoPETs: best is to replace the source text before redacting. Where that is impossible, "the entire line should be redacted, if possible", or enough neighbouring words; redacting only a name "is not secure" [V] (same paper). Lopresti and Spitz (2005): constant-size boxes, cover ascenders and descenders, redact neighbouring words, or re-typeset [V] ([paper](https://www.cse.lehigh.edu/~lopresti/Publications/2005/spie05a.pdf)). UK National Archives: this "may mean disguising the size and shape of the redacted content" [V] ([toolkit](https://cdn.nationalarchives.gov.uk/documents/information-management/redaction_toolkit.pdf)).

**JPEG residue next to the box**

- JPEG spreads each pixel's influence across its block, so traces can remain after the text itself is blacked out. Ho and Chang found these can identify low-entropy content, with more certainty when the redacted copy is saved at *higher* quality than the original [V, abstract] ([paper](https://link.springer.com/chapter/10.1007/978-3-540-88961-8_7)).
- My test [M]: eight five-letter names in a fixed-width font behind identical boxes (so width leaks nothing), 300 dpi, JPEG quality 76 with 4:2:0 chroma, five alignments, 20 name pairs, no scanner noise.

| Margin beyond ink (source pixels) | Black ink: pairs still distinguishable | Blue ink: pairs still distinguishable |
|---|---|---|
| 0 | 20 of 20 | 20 of 20 |
| 4 | 18 of 20 | 20 of 20 |
| 8 | **0 of 20** | 16 of 20 |
| 15 | 0 of 20 | 4 of 20 |
| 16 | 0 of 20 | **0 of 20** |

  Re-saving at quality 60 did not remove the difference at margin 0. This shows the channel exists and how far it reaches. It is not a recovery rate for real scans.

**Other visible leaks**

- **Blur and pixelation are reversible.** Kumar recovered 100% from ImageMagick blur and pixelation and GIMP blur [V] ([paper](https://arxiv.org/abs/2612.30426)). Hill et al. (2016) call mosaicing and blurring "not viable" [S, abstract] ([paper](https://petsymposium.org/popets/2016/popets-2016-0047.php)).
- **Semi-transparent or thin cover.** A 95%-opaque layer still allowed 99.55% matching [V] (Kumar). The D.C. Circuit warns that marker or translucent tape before scanning can show through, "Especially if that same data repeats" [V] ([guide](https://www.cadc.uscourts.gov/sites/cadc/files/ecfRedactionGuide.pdf)).
- **Context.** RedactBuster infers the *type* of a redacted entity, scoring 0.958 to 0.985 on one benchmark [V] ([paper](https://arxiv.org/html/2404.12991v1)). LLMs re-identified pseudonymous online accounts with 68% recall at 90% precision [V, abstract] ([paper](https://arxiv.org/abs/2602.16800)), but did poorly on anonymised Swiss rulings in 2024 [S] ([paper](https://aclanthology.org/2024.findings-naacl.157)).
- **Printer tracking dots** can encode serial number and print time, and would survive a colour raster [S] ([EFF](https://www.eff.org/pages/list-printers-which-do-or-do-not-display-tracking-dots)).

**Does a raster rebuild remove the leak?**

| Leak | Removed? | Control |
|---|---|---|
| Hidden text, layers, metadata, revisions, attachments, forms, fonts | Yes, if the output is built from pixels only | Structural allow-list on output |
| Sub-pixel glyph positions | Reduced to pixel precision | - |
| Box width, or gap between neighbours | **No** | Full-field or line-end boxes, or re-anchored text |
| Ascenders, descenders, anti-aliased edges | **No**, if the box is tight | Union of loose and tight boxes, plus margin |
| JPEG halo | **No** | Expand to the *source* image's 8 or 16 px block grid |
| Near-white or low-contrast text | **No** | OCR a contrast-stretched copy |
| Handwriting, faces, barcodes, number plates, tracking dots | **No** | Human review; greyscale output for the dots |
| Same identity repeated; context | **No** | Bundle-wide consistency check |
| Missed detections | **No** | Human review |

**Checklist: hidden content to exclude**

The NSA's eleven categories are metadata; embedded and attached files; scripts; hidden layers; embedded search index; stored form data; review comments; hidden page, image and update data; obscured text and images; undisplayed PDF comments; unreferenced data [V, via [Adhatarao and Lauradoux](https://ar5iv.labs.arxiv.org/html/2103.02707)]. Expanded list, with items lacking a link drawn from my knowledge of the format [U]:

1. **File:** earlier revisions from incremental saves; orphaned objects; bytes before the header or after the final `%%EOF`; `%` comments.
2. **Metadata:** Info dictionary; XMP on the document, pages, images and fonts; `/PieceInfo`; `/ID`; producer strings; ICC profile text.
3. **Navigation:** bookmarks ([leaked in the EU-AstraZeneca contract](https://www.theregister.com/2021/01/29/eu_commission_vaccine_contract_redaction_fail/) [S]); named destinations; page labels; link addresses.
4. **Structure tree:** `/Alt`, `/ActualText`, `/E`, `/T`.
5. **Forms:** `/V`, `/DV`, rich text, cached appearances; XFA; JavaScript; submit addresses.
6. **Signatures:** signer, reason, location, certificates.
7. **Annotations:** comments, authors, dates, popups; unapplied redaction marks; hidden or no-view flags; sound, video, 3D.
8. **Attachments:** embedded files, associated files, portfolios, page thumbnails, search index.
9. **Page content:** hidden layers; invisible, white, tiny, clipped or off-page text; text under shapes; content outside the crop box; unused form XObjects and patterns.
10. **Images:** full image behind a crop or mask; alternates; EXIF, GPS and embedded thumbnails; pixels under a separate overlay.
11. **Fonts:** subset glyph lists, width tables, ToUnicode maps, subset names.
12. **Old OCR layer** behind a scan.
13. **Outside the PDF:** file and folder names ([NSA: the filename may be sensitive](https://www.ca7.uscourts.gov/assets/pdf/nsa-redact.pdf) [V]), zip metadata, logs, temporary files, thumbnail caches.

Sanitising often fails: of 75 agencies studied, 7 sanitised PDFs, and 65% of those files still leaked [V] ([study](https://ar5iv.labs.arxiv.org/html/2103.02707)).

**Real incidents**

| When | What happened | Root cause |
|---|---|---|
| NZ, Aug-Nov 2025 | Ministry of Social Development published five abuse claimants' names in an OIA response; Google AI summaries still showed them days later [V] ([RNZ](https://www.rnz.co.nz/news/national/579979/ministry-privacy-breach-sees-the-names-of-five-people-seeking-compensation-for-sexual-abuse-published)) | "Human error" |
| NZ, 2013 | Police Operation Canary files, about 430 documents [S] ([Stuff](https://www.stuff.co.nz/national/politics/8331505/Police-blunder-unmasks-secret-files)) | Text under boxes could be copied |
| Australia, 2026 | Statistics bureau FOI release [V, complainant's account] ([article](https://rationalist.com.au/abs-blames-system-error-for-blocking-damning-statement-about-census-religion-question/)) | "A system error created faux redactions" |
| **UK, Aug 2026** | ICO enforcement notice and reprimand to the Metropolitan Police. The defendant in a stalking case was served the victim's new address and phone number and three witnesses' details, then rang the victim [V] ([ICO](https://cy.ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/08/metropolitan-police-service-issued-with-enforcement-notice-and-reprimand-following-data-protection-failures/)) | Never redacted; inadequate checking; no specialist training |
| US, Jan 2019 and Oct 2024 | Manafort filing [S] ([NPR](https://www.npr.org/2019/01/08/683327144/manafort-allegedly-shared-2016-polling-with-associate-linked-to-russian-intellig)); Kentucky v TikTok [S] ([NPR](https://www.npr.org/2024/10/11/g-s1-27676/tiktok-redacted-documents-in-teen-safety-lawsuit-revealed)) | Live text left under the boxes |
| US, June 2023 | FTC v Microsoft [S] ([Schneier](https://www.schneier.com/blog/archives/2023/06/redacting-documents-with-a-black-sharpie-doesnt-work.html)) | Marker visible after scanning |
| US, Dec 2025 | DOJ Epstein release: datasets 01-07 were redacted in pixels with no recoverable text, but orphaned metadata remained; other court PDFs had overlay-only boxes [S] ([summary](https://ascii.co.uk/news/article/news-20260206-becbc299/pdf-forensics-deep-dive-doj-epstein-files-reveal-sanitizatio) of a [PDF Association analysis](https://pdfa.org/a-case-study-in-pdf-forensics-the-epstein-pdfs/) I could not open) | Mixed |

NZ Police's own breach policy gives "failure to redact witness details in a criminal disclosure pack" as an example [V] ([policy](https://www.police.govt.nz/sites/default/files/publications/privacy-breach-management-221026.pdf)).

**Official guidance**

| Body | Position |
|---|---|
| **NZ Police criminal disclosure chapter, current at 5 Oct 2026** [V] ([PDF](https://www.police.govt.nz/sites/default/files/publications/criminal-disclosure-051026.pdf)) | "Manual redaction processes are prohibited". "Only Adobe DC Pro 9 or an upgraded version must be used". A supervisor must confirm redactions were "carried out fully and appropriately" |
| NZ Police electronic redaction chapter, 2023 [V] ([PDF](https://www.police.govt.nz/sites/default/files/publications/electronic-redaction-271123.pdf)) | No same-colour highlighting, manual covering, or "a marker pen and photocopier". Sanitise even unredacted documents. Keep a separate marked-up version |
| UK National Archives, 2022 [V] ([toolkit](https://cdn.nationalarchives.gov.uk/documents/information-management/redaction_toolkit.pdf)) | **PDFs "should be roundtripped via a simple image format"**; prefers BMP because it cannot hold metadata |
| UK ICO, July 2025, under review [V] ([guide](https://cy.ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/security/disclosing-documents-to-the-public-securely/how-do-we-avoid-an-accidental-breach-when-redacting-information/)) | No rectangles over live text; blur may be reversible; solid colour exported to an image; check samples |
| NSA, 2005 [V] ([PDF](https://www.ca7.uscourts.gov/assets/pdf/nsa-redact.pdf)) | Information must be "actually removed", not hidden |
| US courts: [D.C. Circuit](https://www.cadc.uscourts.gov/sites/cadc/files/ecfRedactionGuide.pdf), [D. Minnesota](https://www.mnd.uscourts.gov/sites/mnd/files/Best_Practices-Redaction_of_Information.pdf) [V] | Best to remove the text at source. Both warn that find-and-replace misses name variants |
| Australian Cyber Security Centre, 2021 [S] ([PDF](https://www.cyber.gov.au/sites/default/files/2023-03/PROTECT%20-%20An%20Examination%20of%20the%20Redaction%20Functionality%20of%20Adobe%20Acrobat%20Pro%20DC%202017%20%28October%202021%29.pdf)) | Tested Acrobat Pro DC 2017; no redacted content recovered |
| Australian bodies [S]: [Federal Court](https://www.fedcourt.gov.au/online-services/preparing-documents-for-the-court/guide-to-redacting-documents-in-electronic-form), [Victoria](https://ovic.vic.gov.au/?p=8457), [South Australia](https://www.archives.sa.gov.au/managing-information/freedom-of-information-south-australia/resources-for-applying-foi-exemptions/foi-and-the-redaction-of-documents) | No shapes over live text; remove the data itself |

### Inferences
- The Police rule binds Police staff, not law firms. It does mean Police could not use another tool to redact documents under current policy.
- Shifting the rest of a line reaches zero leakage but alters how the evidence looks. Covering to the end of the line or field is easier to defend in disclosure.
- Resolution is not a useful control. Going from 600 to 300 dpi costs an attacker only about 0.6 bits.
- Keep one stored mask per document and reuse it for every re-export.
- Fixed-length pseudonyms avoid a width leak, but numbering them alphabetically would leak name order.
- The 8 or 16 px margin is in *source image* pixels. If a 200 dpi scan is rendered at 300 dpi, scale the margin too.

### Gaps
- No technique-level redaction guidance found from the NZ Privacy Commissioner, Ombudsman, Law Society, or Australia's OAIC and National Archives, after repeat searches.
- No study found that measures width or JPEG leakage on real, noisy scanned disclosure, after a repeat search.
- Adobe's list of hidden-information types and the NSA's 2008 PDF paper could not be opened, so part of the checklist rests on my own knowledge.

---

## 3. What should a rebuilt raster PDF look like, and what does it cost?

### Takeaway
Use JPEG or Flate for grey and colour pages, optionally CCITT G4 for clean black text, and avoid JBIG2. Plan for large files, a second OCR pass, and a real loss of accessibility.

### Cited Findings

**Size per A4 page** [M]. KB per page, one synthetic page each, Windows encoders, greyscale unless noted. "Scan-like" adds slight skew and random noise (SD 3.9 grey levels), which is harsher than most real scans for lossless coding.

| Page | dpi | Flate/PNG | JPEG q60 | JPEG q76 | CCITT G4 (1-bit) |
|---|---|---|---|---|---|
| Clean text, about 536 words | 150 / 200 / 300 | 142 / 197 / 322 | 266 / 402 / 716 | 332 / 499 / 882 | 36 / 48 / 69 |
| Scan-like text | 150 / 200 / 300 | 1,331 / 2,313 / 5,065 | 270 / 433 / 835 | 385 / 628 / 1,238 | 36 / 49 / 73 |
| Photo with noise | 150 / 200 / 300 | 1,077 / 1,906 / 4,268 | 65 / 111 / 240 | 128 / 222 / 489 | unsuitable |

For 20,000 scan-like pages at 300 dpi that is about 104 GB in Flate, 25 GB in JPEG q76, or 1.5 GB in G4. At 200 dpi and q60 it is about 9 GB. JPEG 2000 and JBIG2 were not measured. As a real-world check, the DOJ release averaged roughly 0.31 MB per page [S] ([summary](https://ascii.co.uk/news/article/news-20260206-becbc299/pdf-forensics-deep-dive-doj-epstein-files-reveal-sanitizatio)).

**Codec safety**

- **JBIG2.** Xerox scanners swapped digits because symbol matching reused similar-looking characters; Germany's BSI later banned it for archiving [V] ([Kriesel](https://dkriesel.com/en/blog/2013/0802_xerox-workcentres_are_switching_written_numbers_when_scanning)). Whether lossless JBIG2 is acceptable is disputed [S] ([PDF Tools](https://blog.pdf-tools.com/2015/07/is-jbig2-soon-banned.html)).
- **PDF/A-2b** allows every standard filter except LZW, and exempts fonts used only for invisible text from embedding [V] ([veraPDF profile](https://raw.githubusercontent.com/veraPDF/veraPDF-validation-profiles/integration/PDF_A/PDFA-2B.xml)). PDF/A-1 forbids JPEG 2000 [S] ([Library of Congress](https://loc.gov/preservation/digital/formats/fdd/fdd000319.shtml)).
- **Lossless or lossy?** It matters, but not in the obvious direction. Lossless output keeps any halo the source JPEG left, and higher-quality output makes it easier to exploit [V, abstract] ([Ho and Chang](https://link.springer.com/chapter/10.1007/978-3-540-88961-8_7)). Overwriting pixels *before* encoding, with enough margin, matters more than the codec (inference).

**Precedent: Dangerzone.** It converts untrusted documents to pixels in a sandbox, then builds a new PDF. It is AGPL-3.0, so it is a design reference only [V] ([repo](https://github.com/freedomofpress/dangerzone)). A December 2026 audit found that attacker-chosen pixels stored losslessly could make the "safe" PDF also a working zip program [V] ([advisory](https://github.com/freedomofpress/dangerzone/security/advisories/GHSA-79hg-q3wg-vjwv)). The fix was to alter pixels slightly at random [V] ([changelog](https://raw.githubusercontent.com/freedomofpress/dangerzone/main/CHANGELOG.md)).

**What courts expect**

- NZ Court of Appeal criminal protocol (2016): documents must be searchable PDF, scans must go through text recognition, and text PDFs should average **under 50 kB per page**. It suggests 300 dpi, or 600 dpi for exact duplication [V] ([protocol](https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/court-of-appeal/electronic-casebooks/caeccr.pdf)). The court's [2026 criminal practice note](https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/court-of-appeal/New-Criminal-Appeal-Pathway-Practice-Note-2026.pdf) says nothing about document format [V].
- The Senior Courts civil protocol also asks for searchable PDF [V] ([protocol](https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/all-benches/Senior-Courts-Civil-Electronic-Document-Protocol-2019.pdf)).
- These govern court casebooks, not disclosure between prosecution and defence.

**Accessibility.** W3C: a document of scanned images of text is "inherently inaccessible" [V] ([PDF7](https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF7)). OCR restores search, but not reliable headings, tables or reading order.

**Searchable text layer**

- Safe pattern: finish the redacted pixels, OCR *those* pixels, and write only that result as invisible text. PoPETs advises OCR after redaction [V] ([paper](https://petsymposium.org/popets/2023/popets-2023-0069.pdf)). Tesseract can emit a text-only layer using a glyphless font [S] ([discussion](https://groups.google.com/g/tesseract-ocr/c/oZeyF4OwVoQ)).
- OCRmyPDF is "not designed to be secure against malware-bearing PDFs" and needs Ghostscript (AGPL) [V] ([docs](https://ocrmypdf.readthedocs.io/en/latest/introduction.html)).

### Inferences: critical view of the raster rebuild

**For:** it is the only approach here that removes every hidden-data category by construction. UK National Archives guidance and Dangerzone both rely on it.

**Against:**

1. **Silent evidence loss.** A page with a broken content stream renders blank with no error [C]. Popups, attachments and hidden layers vanish, as do form values unless `init_forms()` is called. Each must be detected and reported, or the export blocked.
2. **Size.** Scan-like greyscale JPEG pages exceed the 50 kB court guideline by roughly 5 to 25 times. Only 1-bit G4 comes close, and it destroys photos and faint handwriting.
3. **Compute.** Every page needs OCR twice, before and after redaction.
4. **Lost function.** Bookmarks, links, tags, signatures and vector sharpness are gone.
5. **False comfort.** It fixes the famous failures while leaving width, halo and missed names untouched.
6. **The parser is still exposed.** Rendering the malicious input remains the main attack surface.

A missed name also becomes *easier* to find once the output is searchable. That argues for searching the new text layer against the protected-name list before release.

### Gaps
- Real disclosure bundles were not available, so size figures are indicative only.
- PDF/UA requirements and NZ web-accessibility rules for law firms: not checked.

---

## 4. How can redacted output be verified independently?

### Takeaway
No single tool is enough. A generated raster PDF has a tiny expected structure, so a strict allow-list is both practical and strong.

### Cited Findings

| Layer | Catches | Misses | Tools and licences |
|---|---|---|---|
| Structural allow-list | Any unexpected object, revision, attachment, script | Anything visible | pikepdf MPL-2.0 [V]; [pdfcpu](https://raw.githubusercontent.com/pdfcpu/pdfcpu/master/LICENSE.txt) Apache-2.0 [V]; [Arlington model](https://raw.githubusercontent.com/pdf-association/arlington-pdf-model/master/LICENSE) Apache-2.0, which [does not cover](https://raw.githubusercontent.com/pdf-association/arlington-pdf-model/master/README.md) content streams or file structure [V] |
| Format validation | PDF/A faults | Redaction faults | [veraPDF](https://github.com/veraPDF/veraPDF-library) GPLv3+ or MPLv2+ [V] |
| Second renderer | Engine-specific display differences | Shared blind spots | [PDF.js](https://raw.githubusercontent.com/mozilla/pdf.js/master/LICENSE) Apache-2.0 [V]; [hayro](https://docs.rs/crate/hayro/latest) 0.10.0, Rust, Apache-2.0 or MIT, forbids unsafe code, still incomplete [V] |
| Pixel check | Approved box not solid | Under-sized boxes | In-house |
| Re-OCR against the name list | Missed or partly covered names | Handwriting, OCR errors, unknown names | Any OCR engine |
| Byte scan after decompression | Names left in streams | Encoded or split text, pixels | In-house |

- **x-ray** (Free Law Project) 0.4.0, 2026-10-14, BSD-2-Clause, but it pins `PyMuPDF==1.24.14`, which is AGPL or commercial [V] ([pyproject](https://raw.githubusercontent.com/freelawproject/x-ray/main/pyproject.toml)). It finds rectangles over live text. It cannot assess raster pages or width leaks [V] ([repo](https://github.com/freelawproject/x-ray)).
- **excise** (MIT, .NET) checks its results only with independent tools, "never with excise itself" [V] ([repo](https://github.com/marctjones/excise)). It is very small, with 4 stars.
- qpdf drops unreferenced objects by default when it rewrites a file [V] ([manual](https://qpdf.readthedocs.io/en/stable/cli.html)).
- Extracted text can be made to differ from what is displayed [V, abstract] ([PDF Mirage](https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/markwood)). Input checks should compare extracted text with OCR of the rendered page.

### Inferences
- The verifier should share as little code as possible with the exporter, open the *saved* file from disk, and block release on any failure.
- x-ray's method is useful on *incoming* files, to flag someone else's failed redactions. Reimplement it on PDFium rather than ship its dependency.
- Test with planted leaks. A verifier that has never failed a bad file proves nothing.

### Gaps
- Licences for the research tools by [Kumar](https://arxiv.org/abs/2612.30426) and [Vasa](https://github.com/neervasa00000000/Guard): not checked.
- No published error rate found for any redaction-verification tool.
